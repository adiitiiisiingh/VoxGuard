
import json
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "voxguard.db"
BENCHMARK_PATH = ROOT / "benchmarks" / "results.json"

st.set_page_config(
    page_title="VoxGuard | Safety Dashboard",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ VoxGuard")
st.subheader("AI Voice Agent Safety & Invariant Verification")
st.caption("Monitor calls, detect policy violations and inspect audit trails.")

# Load audit logs
logs = []

if DB_PATH.exists():
    try:
        with sqlite3.connect(DB_PATH) as connection:
            logs = pd.read_sql_query(
                "SELECT * FROM audit_logs ORDER BY id DESC",
                connection
            ).to_dict(orient="records")
    except Exception as error:
        st.error(f"Could not read audit database: {error}")
else:
    st.warning("No audit database found. Run the sample audit first.")

# Load benchmark results
benchmark = {}

if BENCHMARK_PATH.exists():
    with open(BENCHMARK_PATH, "r", encoding="utf-8") as file:
        benchmark = json.load(file)

# Summary metrics
total_calls = len(logs)
total_violations = sum(
    row["total_violations"] for row in logs
)

critical_calls = sum(
    row["risk_level"] == "critical" for row in logs
)

high_risk_calls = sum(
    row["risk_level"] in ["high", "critical"] for row in logs
)

st.markdown("## Audit Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Calls Audited", total_calls)
col2.metric("Total Violations", total_violations)
col3.metric("High/Critical Calls", high_risk_calls)
col4.metric("Critical Calls", critical_calls)

st.divider()

# Risk distribution
st.markdown("## Risk Distribution")

if logs:
    risk_df = pd.DataFrame(logs)

    distribution = (
        risk_df["risk_level"]
        .value_counts()
        .reindex(["low", "medium", "high", "critical"], fill_value=0)
    )

    chart_col, detail_col = st.columns([1, 1])

    with chart_col:
        st.bar_chart(distribution)

    with detail_col:
        st.dataframe(
            distribution.rename_axis("Risk Level").reset_index(
                name="Number of Calls"
            ),
            use_container_width=True,
            hide_index=True
        )
else:
    st.info("No audit records available yet.")

st.divider()

# Audit records
st.markdown("## Audit Records")

if logs:
    display_df = pd.DataFrame(logs)

    st.dataframe(
        display_df[
            [
                "id",
                "call_id",
                "risk_score",
                "risk_level",
                "total_violations",
                "created_at"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Inspect Individual Audit")

    selected_id = st.selectbox(
        "Select audit record",
        options=[row["id"] for row in logs],
        format_func=lambda value: next(
            f"{row['call_id']} — {row['risk_level'].upper()}"
            for row in logs if row["id"] == value
        )
    )

    selected_record = next(
        row for row in logs if row["id"] == selected_id
    )

    st.json(json.loads(selected_record["audit_result"]))

st.divider()

# Benchmark section
st.markdown("## Performance Benchmark")

if benchmark:
    b1, b2, b3 = st.columns(3)

    b1.metric(
        "Events Processed",
        f"{benchmark['events_processed']:,}"
    )

    b2.metric(
        "Throughput",
        f"{benchmark['throughput_events_per_second']:,.0f} events/sec"
    )

    b3.metric(
        "P99 Latency",
        f"{benchmark['p99_latency_ms']} ms"
    )

    st.caption(
        "Policy-engine evaluation benchmark. "
        "Not full API or database throughput."
    )
else:
    st.info("Benchmark results not found.")

st.divider()

st.caption(
    "VoxGuard | Deterministic AI Voice Agent Safety Monitoring"
)
