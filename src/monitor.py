import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import requests


def send_slack_alert(webhook_url: str, payload_text: str) -> None:
    if not webhook_url:
        return
    try:
        resp = requests.post(webhook_url, json={"text": payload_text}, timeout=10)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[WARN] Alert delivery failed: {exc}", file=sys.stderr)


def run_checks(df: pd.DataFrame, rules: dict) -> tuple[list[dict], pd.DataFrame]:
    findings = []
    bad_mask = pd.Series(False, index=df.index)

    # 1. Schema check
    required_cols = rules.get("required_columns", [])
    missing_cols = [c for c in required_cols if c not in df.columns]
    findings.append({
        "check": "schema_required_columns",
        "passed": len(missing_cols) == 0,
        "details": f"Missing columns: {missing_cols}" if missing_cols else "All required columns present",
    })
    if missing_cols:
        return findings, df.copy()

    # 2. Uniqueness check
    unique_keys = rules.get("unique_keys", [])
    if unique_keys:
        dup_mask = df.duplicated(subset=unique_keys, keep="first")
        dup_count = int(dup_mask.sum())
        bad_mask = bad_mask | dup_mask
        findings.append({
            "check": "uniqueness",
            "passed": dup_count == 0,
            "details": f"{dup_count} duplicate rows on {unique_keys}",
        })

    # 3. Completeness / Null rate check
    max_null_rate = float(rules.get("max_null_rate", 0.0))
    for col in rules.get("not_null", []):
        null_mask = df[col].isna() | (df[col].astype(str).str.strip() == "")
        null_count = int(null_mask.sum())
        null_rate = null_count / max(len(df), 1)
        bad_mask = bad_mask | null_mask
        findings.append({
            "check": f"not_null:{col}",
            "passed": null_rate <= max_null_rate,
            "details": f"{null_count}/{len(df)} nulls ({null_rate:.1%}, threshold {max_null_rate:.1%})",
        })

    # 4. Range validity
    for col, bounds in rules.get("ranges", {}).items():
        numeric = pd.to_numeric(df[col], errors="coerce")
        invalid_mask = numeric.isna()
        if "min" in bounds:
            invalid_mask = invalid_mask | (numeric < bounds["min"])
        if "max" in bounds:
            invalid_mask = invalid_mask | (numeric > bounds["max"])
        bad_count = int(invalid_mask.sum())
        bad_mask = bad_mask | invalid_mask
        findings.append({
            "check": f"range:{col}",
            "passed": bad_count == 0,
            "details": f"{bad_count} rows outside {bounds}",
        })

    # 5. Allowed values
    for col, allowed in rules.get("allowed_values", {}).items():
        invalid_mask = ~df[col].astype(str).isin(allowed)
        bad_count = int(invalid_mask.sum())
        bad_mask = bad_mask | invalid_mask
        findings.append({
            "check": f"allowed_values:{col}",
            "passed": bad_count == 0,
            "details": f"{bad_count} rows not in {allowed}",
        })

    # 6. Freshness check
    max_age_hours = rules.get("max_age_hours")
    if max_age_hours is not None and "created_at" in df.columns:
        ts = pd.to_datetime(df["created_at"], utc=True, errors="coerce")
        now = datetime.now(timezone.utc)
        stale_mask = ts.isna() | ((now - ts).dt.total_seconds() / 3600.0 > float(max_age_hours))
        stale_count = int(stale_mask.sum())
        bad_mask = bad_mask | stale_mask
        findings.append({
            "check": "freshness:created_at",
            "passed": stale_count == 0,
            "details": f"{stale_count} rows older than {max_age_hours}h or unparseable",
        })

    quarantined = df[bad_mask].copy()
    return findings, quarantined


def main() -> int:
    parser = argparse.ArgumentParser(description="Automated Data Quality Monitor")
    parser.add_argument("--data", required=True, help="Path to CSV input")
    parser.add_argument("--rules", required=True, help="Path to rules JSON")
    parser.add_argument("--out-dir", default="reports", help="Output directory")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on failures")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    q_dir = out_dir / "quarantine"
    q_dir.mkdir(parents=True, exist_ok=True)

    with open(args.rules, "r", encoding="utf-8") as f:
        rules = json.load(f)

    df = pd.read_csv(args.data)
    findings, quarantined = run_checks(df, rules)

    run_ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    failed = [item for item in findings if not item["passed"]]

    quarantine_path = q_dir / f"quarantine_{run_ts}.csv"
    quarantined.to_csv(quarantine_path, index=False)

    report = {
        "dataset": rules.get("dataset_name", "dataset"),
        "run_timestamp_utc": run_ts,
        "row_count": len(df),
        "quarantined_rows": len(quarantined),
        "quarantine_file": str(quarantine_path),
        "passed_all": len(failed) == 0,
        "failed_checks": len(failed),
        "findings": findings,
    }

    json_path = out_dir / "latest_report.json"
    md_path = out_dir / "latest_report.md"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = [
        f"# Data Quality Report — {report['dataset']}",
        f"- **Run (UTC):** {run_ts}",
        f"- **Rows Scanned:** {len(df)} | **Quarantined:** {len(quarantined)}",
        f"- **Status:** {'PASS' if not failed else f'FAIL ({len(failed)} checks)'}",
        "",
        "| Check | Status | Details |",
        "|---|---|---|",
    ]
    for item in findings:
        status = "PASS" if item["passed"] else "FAIL"
        lines.append(f"| `{item['check']}` | {status} | {item['details']} |")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if failed:
        summary = (
            f"DQ ALERT [{report['dataset']}]: {len(failed)}/{len(findings)} checks failed "
            f"({len(quarantined)} rows quarantined). See {md_path}."
        )
        print(summary)
        send_slack_alert(os.getenv("SLACK_WEBHOOK_URL", ""), summary)
        return 1 if args.strict else 0

    print(f"DQ PASS [{report['dataset']}]: all {len(findings)} checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
