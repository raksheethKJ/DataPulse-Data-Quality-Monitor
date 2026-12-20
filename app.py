
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.monitor import run_checks

BASE = Path(__file__).resolve().parent

# Page configuration
st.set_page_config(
    page_title="DataPulse | Data Quality Monitor",
    page_icon="📊",
    layout="wide"
)

# Dashboard heading
st.title("📊 DataPulse")
st.subheader("Automated Data Quality Monitoring System")
st.caption("Data Engineering | Data Validation | Data Governance")

# Sidebar
with st.sidebar:
    st.header("Pipeline Configuration")

    uploaded_file = st.file_uploader(
        "Upload CSV Dataset",
        type=["csv"]
    )

    st.info(
        "The sample orders dataset will be used "
        "if no file is uploaded."
    )

    run = st.button(
        "Run Quality Checks",
        type="primary",
        use_container_width=True
    )

    st.divider()

    st.markdown("### Technologies")
    st.markdown("""
    - Python
    - Pandas
    - Streamlit
    - Plotly
    - GitHub Actions
    """)

# Load validation rules
with open(BASE / "config/rules.json", encoding="utf-8") as f:
    rules = json.load(f)

# Load dataset
try:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        dataset_name = uploaded_file.name
    else:
        df = pd.read_csv(BASE / "data/sample_orders.csv")
        dataset_name = "sample_orders.csv"

except Exception as exc:
    st.error(f"Unable to read dataset: {exc}")
    st.stop()

# Run the monitoring engine
if run or "result" not in st.session_state:
    try:
        findings, quarantine = run_checks(df, rules)

        st.session_state.result = (
            df.copy(),
            findings,
            quarantine,
            dataset_name
        )

    except Exception as exc:
        st.error(f"Validation failed: {exc}")
        st.stop()

df, findings, quarantine, dataset_name = st.session_state.result

# Prepare validation results
results = pd.DataFrame(findings)

results["Status"] = results["passed"].map({
    True: "PASS",
    False: "FAIL"
})

# Calculate dashboard metrics
total = len(findings)
passed = sum(item["passed"] for item in findings)
failed = total - passed

score = (passed / total * 100) if total else 0

total_records = len(df)
quarantined_records = len(quarantine)
valid_records = total_records - quarantined_records

st.caption(f"Current Dataset: {dataset_name}")

# KPI cards
c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Records Scanned", total_records)
c2.metric("Check Pass Rate", f"{score:.2f}%")
c3.metric("Passed Checks", passed)
c4.metric("Failed Checks", failed)
c5.metric("Quarantined Rows", quarantined_records)

# Quality alert
if failed > 0:
    st.error(
        f"Data Quality Alert: {failed} out of "
        f"{total} validation checks failed."
    )
else:
    st.success("All data quality checks passed!")

st.divider()

# Dashboard charts
left, right = st.columns(2)

with left:
    st.subheader("Validation Results")

    chart_data = pd.DataFrame({
        "Status": ["Passed", "Failed"],
        "Count": [passed, failed]
    })

    fig = px.pie(
        chart_data,
        names="Status",
        values="Count",
        hole=0.65,
        color="Status",
        color_discrete_map={
            "Passed": "#22c55e",
            "Failed": "#ef4444"
        }
    )

    fig.update_layout(
        annotations=[{
            "text": f"{score:.1f}%",
            "x": 0.5,
            "y": 0.5,
            "font_size": 24,
            "showarrow": False
        }]
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Record Quality Analysis")

    row_data = pd.DataFrame({
        "Status": ["Valid", "Quarantined"],
        "Records": [
            valid_records,
            quarantined_records
        ]
    })

    fig2 = px.bar(
        row_data,
        x="Status",
        y="Records",
        color="Status",
        text="Records",
        color_discrete_map={
            "Valid": "#22c55e",
            "Quarantined": "#ef4444"
        }
    )

    fig2.update_layout(showlegend=False)

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# Dashboard tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "Validation Report",
    "Quarantined Records",
    "Source Dataset",
    "Quality Rules"
])

# Validation report
with tab1:
    st.subheader("Detailed Validation Report")

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Validation Report",
        data=results.to_csv(index=False),
        file_name="validation_report.csv",
        mime="text/csv"
    )

# Quarantined records
with tab2:
    st.subheader("Quarantined Records")

    if quarantine.empty:
        st.success("No records were quarantined.")
    else:
        st.warning(
            f"{quarantined_records} records were quarantined."
        )

        st.dataframe(
            quarantine,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download Quarantined Records",
            data=quarantine.to_csv(index=False),
            file_name="quarantined_records.csv",
            mime="text/csv"
        )

# Original dataset
with tab3:
    st.subheader("Source Dataset")

    st.write(f"Total Records: {total_records}")
    st.write(f"Total Columns: {len(df.columns)}")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

# Configured quality rules
with tab4:
    st.subheader("Configured Data Quality Rules")
    st.json(rules)

# Footer
st.divider()

st.caption(
    "DataPulse | Automated Data Quality Engineering Platform"
)
