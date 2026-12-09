from __future__ import annotations

import streamlit as st

from orbit.ingestion.loader import load_event_log
from orbit.analytics.summary import build_summary, activity_counts, transition_counts
from orbit.analytics.process import case_metrics, process_variants, categorical_change_counts, lifecycle_transition_counts

st.set_page_config(page_title="ORBIT | Operations Intelligence", page_icon="🛰️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px;}
.hero {padding: 1.5rem 1.7rem; border: 1px solid rgba(128,128,128,.25); border-radius: 16px;
       background: linear-gradient(115deg, rgba(37,99,235,.13), rgba(14,165,233,.04));}
.eyebrow {text-transform: uppercase; letter-spacing: .16em; font-size: .72rem; font-weight: 700; opacity: .7;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><div class="eyebrow">Operational Resilience · Process Intelligence</div><h1>ORBIT</h1><p>Understand where incidents wait, how work moves, and which process patterns deserve attention.</p></div>', unsafe_allow_html=True)
st.caption("Research-led prototype · BPI Challenge 2013 incident log · No preloaded or fabricated operational data")

with st.sidebar:
    st.header("Data workspace")
    uploaded = st.file_uploader("Upload an event log", type=["csv", "xes", "gz"])
    st.caption("CSV: select case, activity and timestamp fields after upload. XES: standard event-log attributes are detected where possible.")
    st.divider()
    st.markdown("**Expected minimum fields**")
    st.markdown("- Case identifier\n- Activity name\n- Event timestamp")

if uploaded is None:
    st.info("Upload the official incident event log to begin. The repository intentionally ships without third-party dataset records.")
    st.subheader("What this workspace calculates")
    cols = st.columns(3)
    cols[0].metric("Case-level", "Elapsed span & variants")
    cols[1].metric("Event-level", "Activities & transitions")
    cols[2].metric("Quality", "Missingness & chronology")
    st.markdown("### Research guardrails")
    st.markdown("- Event counts are not case counts.\n- Elapsed time is not active handling time.\n- Resource/group labels are not verified employee/team identities.\n- Predictive models will be added only after leakage checks.")
    st.stop()

try:
    frame = load_event_log(uploaded)
except Exception as exc:
    st.error(f"Could not read this event log: {exc}")
    st.stop()

st.subheader("Map your event-log columns")
columns = list(frame.columns)
def guess(options: list[str], fallback: str) -> str:
    lower = {str(c).lower(): c for c in columns}
    for option in options:
        if option in lower:
            return lower[option]
    return fallback if fallback in columns else columns[0]

a, b, c = st.columns(3)
case_col = a.selectbox("Case ID", columns, index=columns.index(guess(["case:concept:name", "case_id", "caseid", "case", "incident_id"], columns[0])))
activity_col = b.selectbox("Activity", columns, index=columns.index(guess(["concept:name", "activity", "activity_name", "event"], columns[min(1, len(columns)-1)])))
time_col = c.selectbox("Timestamp", columns, index=columns.index(guess(["time:timestamp", "timestamp", "event_time", "datetime", "created"], columns[min(2, len(columns)-1)])))

summary = build_summary(frame, case_col, activity_col, time_col)
cases = case_metrics(frame, case_col, activity_col, time_col)
variants = process_variants(frame, case_col, activity_col, time_col, top_n=15)

st.divider()
st.subheader("Event-log overview")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Cases", f"{summary['cases']:,}")
m2.metric("Events", f"{summary['events']:,}")
m3.metric("Activities", f"{summary['activities']:,}")
m4.metric("Cases with valid timestamps", f"{summary['cases_with_valid_timestamps']:,}")

tab_flow, tab_cases, tab_handoffs, tab_quality = st.tabs(["Event flow", "Case performance", "Categorical changes", "Data quality"])

with tab_flow:
    left, right = st.columns(2)
    with left:
        st.markdown("#### Most frequent activities")
        st.bar_chart(activity_counts(frame, activity_col).head(15).set_index("activity"))
    with right:
        st.markdown("#### Most frequent directly-following transitions")
        transitions = transition_counts(frame, case_col, activity_col, time_col).head(15)
        if not transitions.empty:
            transitions["transition"] = transitions["from_activity"].astype(str) + " → " + transitions["to_activity"].astype(str)
            st.bar_chart(transitions.set_index("transition")["count"])
        else:
            st.write("No valid consecutive transitions could be calculated.")
    # Lifecycle/status is a separate XES attribute from the activity label.
    lifecycle_col = "lifecycle:transition" if "lifecycle:transition" in frame.columns else None
    if lifecycle_col:
        st.markdown("#### Lifecycle/status transition patterns")
        st.caption("Status-to-status transitions are separate from activity transitions. Inter-event gaps are timestamp differences, not verified waiting or handling time.")
        status_transitions = lifecycle_transition_counts(frame, case_col, lifecycle_col, time_col).head(12)
        if not status_transitions.empty:
            status_transitions["status_transition"] = status_transitions["from_status"].astype(str) + " → " + status_transitions["to_status"].astype(str)
            st.bar_chart(status_transitions.set_index("status_transition")["count"])
            st.dataframe(status_transitions[["from_status", "to_status", "count", "cases", "median_interevent_hours", "p90_interevent_hours"]], use_container_width=True, hide_index=True)
        else:
            st.info("No valid consecutive lifecycle/status transitions were found.")

    st.markdown("#### Most common process variants")
    if not variants.empty:
        st.dataframe(variants, use_container_width=True, hide_index=True)
    else:
        st.info("No valid process sequences were available.")

with tab_cases:
    st.markdown("#### First-to-last event span")
    st.caption("Elapsed calendar time between the first and last recorded event in a case. This is not active handling time.")
    if not cases.empty:
        metric_cols = st.columns(3)
        metric_cols[0].metric("Median elapsed span", f"{cases['elapsed_hours'].median() / 24:.2f} days")
        metric_cols[1].metric("90th percentile", f"{cases['elapsed_hours'].quantile(.90) / 24:.2f} days")
        metric_cols[2].metric("Maximum", f"{cases['elapsed_hours'].max() / 24:.2f} days")
        st.bar_chart(cases["elapsed_hours"].clip(upper=cases["elapsed_hours"].quantile(.95)).value_counts(bins=20).sort_index())
        st.dataframe(cases.sort_values("elapsed_hours", ascending=False).head(25), use_container_width=True, hide_index=True)
    else:
        st.info("No cases with valid case, activity and timestamp fields were available.")

with tab_handoffs:
    candidates = [column for column in ["org:group", "org:resource"] if column in frame.columns]
    st.markdown("#### Categorical label-change proxy")
    st.caption("A change in a recorded label between consecutive events. This does not prove a person-to-person or team-to-team handoff.")
    if candidates:
        category_col = st.selectbox("Categorical field", candidates)
        changes = categorical_change_counts(frame, case_col, activity_col, time_col, category_col)
        if not changes.empty:
            st.metric("Cases with at least one recorded label change", f"{int((changes['label_changes'] > 0).sum()):,}")
            st.metric("Total recorded label changes", f"{int(changes['label_changes'].sum()):,}")
            st.dataframe(changes.sort_values("label_changes", ascending=False).head(25), use_container_width=True, hide_index=True)
    else:
        st.info("No org:group or org:resource field was found in this upload.")

with tab_quality:
    st.markdown("#### Validation notes")
    for note in summary["notes"]:
        st.write(f"- {note}")
    st.dataframe(summary["quality_frame"], use_container_width=True, hide_index=True)
    st.download_button("Download validation summary (CSV)", summary["quality_frame"].to_csv(index=False), "orbit_validation_summary.csv", "text/csv")

with st.expander("Preview uploaded records"):
    st.dataframe(frame.head(100), use_container_width=True)
