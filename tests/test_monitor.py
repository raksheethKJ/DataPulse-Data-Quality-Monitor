from pathlib import Path
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from monitor import run_checks


RULES = {
    "dataset_name": "test_orders",
    "required_columns": ["order_id", "customer_id", "amount", "status", "created_at"],
    "unique_keys": ["order_id"],
    "not_null": ["order_id", "customer_id", "amount", "created_at"],
    "ranges": {"amount": {"min": 0.01, "max": 1000000.0}},
    "allowed_values": {"status": ["PENDING", "PAID", "SHIPPED", "CANCELLED"]},
    "max_null_rate": 0.0,
    "max_age_hours": 48,
}


def test_clean_dataset_passes():
    df = pd.DataFrame([
        {
            "order_id": 1,
            "customer_id": "C1",
            "amount": 100.0,
            "status": "PAID",
            "created_at": pd.Timestamp.now(tz="UTC").isoformat(),
        }
    ])
    findings, quarantined = run_checks(df, RULES)
    assert all(f["passed"] for f in findings)
    assert quarantined.empty


def test_dirty_dataset_flags_and_quarantines():
    df = pd.DataFrame([
        {"order_id": 1, "customer_id": "C1", "amount": 100.0, "status": "PAID", "created_at": pd.Timestamp.now(tz="UTC").isoformat()},
        {"order_id": 1, "customer_id": "C1", "amount": -5.0, "status": "BAD", "created_at": "2020-01-01T00:00:00Z"},
    ])
    findings, quarantined = run_checks(df, RULES)
    failed_names = {f["check"] for f in findings if not f["passed"]}
    assert "uniqueness" in failed_names
    assert "range:amount" in failed_names
    assert "allowed_values:status" in failed_names
    assert "freshness:created_at" in failed_names
    assert len(quarantined) == 1
