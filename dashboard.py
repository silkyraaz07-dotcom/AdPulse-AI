import streamlit as st
import json
import io
import sqlite3
import pandas as pd

from pathlib import Path
from contextlib import redirect_stdout

def run_agent(question):
    print("Live AI investigations are disabled in this shared demo.")
from tool_executor import execute_tool
from trace_analytics import (
    load_events,
    group_traces,
    calculate_metrics
)


BASE = Path(__file__).parent

st.set_page_config(
    page_title="AdPulse AI",
    page_icon="📊",
    layout="wide"
)

st.title("AdPulse AI")
st.caption(
    "Intelligent Advertising Observability Platform"
)

st.sidebar.header("AdPulse AI")
st.sidebar.info(
    "AI-powered revenue anomaly detection, "
    "root cause investigation and observability."
)

st.sidebar.caption(
    "Prototype using synthetic advertising data."
)

tab1, tab2, tab3 = st.tabs([
    "AI Investigation",
    "AI Observability",
    "AI Evaluation"
])


# =====================================
# TAB 1: AI INVESTIGATION
# =====================================

with tab1:

    st.header("Publisher Revenue Intelligence")

    publishers = [
        "Publisher A",
        "Publisher B",
        "Publisher C"
    ]

    columns = st.columns(3)

    for col, publisher in zip(columns, publishers):

        result = execute_tool(
            "detect_anomaly",
            {"publisher": publisher}
        )

        with col:

            st.subheader(publisher)

            if "error" in result:
                st.error("Data unavailable")

            elif result.get("is_anomaly"):
                st.error("Revenue anomaly detected")

            else:
                st.success("Normal performance")

    st.subheader("Revenue Trends")

    with sqlite3.connect(
        f"file:{BASE / 'adpulse.db'}?mode=ro",
        uri=True
    ) as conn:

        data = pd.read_sql_query(
            """
            SELECT date, publisher, revenue
            FROM advertising_metrics
            ORDER BY date
            """,
            conn
        )

    chart_data = data.pivot(
        index="date",
        columns="publisher",
        values="revenue"
    )

    st.line_chart(chart_data)

    st.divider()

    st.subheader("Ask AdPulse AI")

    question = st.text_input(
        "Enter your investigation question",
        value="Why did Publisher A's revenue decline?"
    )

    if st.button(
       "Run Investigation",
type="primary",
disabled=True
    ):

        if question.strip():

            with st.spinner(
                "Investigating advertising performance..."
            ):

                buffer = io.StringIO()

                with redirect_stdout(buffer):
                    run_agent(question)

                output = buffer.getvalue()

                if "AdPulse AI Response:" in output:

                    answer = output.split(
                        "AdPulse AI Response:", 1
                    )[1].split(
                        "--- Observability Summary ---", 1
                    )[0].strip()

                    st.session_state["answer"] = answer

                else:
                    st.session_state["answer"] = (
                        "Investigation did not complete."
                    )

                st.session_state["execution_log"] = output

    if "answer" in st.session_state:

        st.markdown(
            st.session_state["answer"]
        )

        with st.expander("Agent execution details"):

            st.code(
                st.session_state["execution_log"],
                language="text"
            )


# =====================================
# TAB 2: AI OBSERVABILITY
# =====================================

with tab2:

    st.header("Agent Performance")

    try:

        events = load_events()
        traces = group_traces(events)
        metrics = calculate_metrics(traces)

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Total Investigations",
            metrics["total_investigations"]
        )

        c2.metric(
            "Completion Rate",
            f'{metrics["completion_rate_pct"]}%'
        )

        c3.metric(
            "P95 Latency",
            f'{metrics["p95_latency_seconds"]:.2f}s'
        )

        c4, c5, c6 = st.columns(3)

        c4.metric(
            "Average Tokens",
            f'{metrics["average_tokens"]:,.0f}'
        )

        c5.metric(
            "Tool Failure Rate",
            f'{metrics["tool_failure_rate_pct"]}%'
        )

        c6.metric(
            "P50 Latency",
            f'{metrics["p50_latency_seconds"]:.2f}s'
        )

        st.subheader("Component Latency")

        latency_data = pd.DataFrame({
            "Component": ["LLM", "Tools"],
            "Seconds": [
                metrics["average_llm_latency_seconds"],
                metrics["average_tool_latency_seconds"]
            ]
        })

        st.bar_chart(
            latency_data.set_index("Component")
        )

        st.subheader("Investigation History")

        history = []

        for trace_id, trace_events in traces.items():

            if not any(
                e["event"] == "llm_started"
                for e in trace_events
            ):
                continue

            for event in trace_events:

                if event["event"] == "trace_completed":

                    history.append({
                        "Trace ID": trace_id,
                        "Timestamp": event["timestamp"],
                        "Status": event["status"],
                        "Duration (s)": event[
                            "duration_seconds"
                        ]
                    })

        st.dataframe(
            pd.DataFrame(history),
            use_container_width=True
        )

    except FileNotFoundError:

        st.info(
            "Run an investigation to generate telemetry."
        )


# =====================================
# TAB 3: AI EVALUATION
# =====================================

with tab3:

    st.header("AI Quality and Evaluation")

    evaluation_file = (
        BASE / "evaluation_results.json"
    )

    if evaluation_file.exists():

        evaluation = json.loads(
            evaluation_file.read_text()
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Overall Evaluation Score",
            f'{evaluation["overall_score_pct"]}%'
        )

        c2.metric(
            "Passed Checks",
            evaluation["passed_checks"]
        )

        c3.metric(
            "Failed Checks",
            evaluation["failed_checks"]
        )

        st.subheader("Publisher Evaluation")

        rows = []

        for result in evaluation["results"]:

            row = {
                "Publisher": result["publisher"],
                "Score (%)": result["score_pct"],
                "Latency (s)": result["latency_seconds"],
                "Tokens": result["total_tokens"]
            }

            for name, passed in result["checks"].items():

                row[name] = (
                    "N/A" if passed is None
                    else "PASS" if passed
                    else "FAIL"
                )

            rows.append(row)

        evaluation_df = pd.DataFrame(rows)

        st.dataframe(
            evaluation_df,
            use_container_width=True
        )

        st.bar_chart(
            evaluation_df.set_index(
                "Publisher"
            )["Score (%)"]
        )

        st.subheader("Backend Guardrails")

        for name, passed in evaluation[
            "guardrails"
        ].items():

            if passed:
                st.success(name)
            else:
                st.error(name)

        st.subheader("Claims Requiring Review")

        for result in evaluation["results"]:

            claims = result.get(
                "claims_requiring_review", []
            )

            if claims:

                st.warning(
                    result["publisher"]
                    + ": "
                    + ", ".join(claims)
                )

        st.caption(
            "Evaluation results reflect the most "
            "recent saved evaluation run."
        )

    else:

        st.info(
            "Run python evaluate.py to generate "
            "evaluation results."
        )