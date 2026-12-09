from __future__ import annotations

import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

from orbit.ingestion.loader import load_event_log
from orbit.analytics.summary import build_summary, activity_counts, transition_counts
from orbit.analytics.process import case_metrics, process_variants, categorical_change_counts, lifecycle_transition_counts, lifecycle_pair_details, grouped_lifecycle_gap_summary, last_recorded_status_profile
from orbit.analytics.statistics import build_case_level_gap_dataset, kruskal_group_comparisons, fit_gap_risk_model
from orbit.analytics.predictive import build_early_case_dataset, fit_early_risk_model
from orbit.analytics.network import build_label_transition_network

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

tab_flow, tab_cases, tab_handoffs, tab_network, tab_bottleneck, tab_statistical, tab_predictive, tab_quality = st.tabs(["Event flow", "Case performance", "Categorical changes", "Network analysis", "Bottleneck investigation", "Statistical validation", "Predictive monitoring", "Data quality"])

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


with tab_network:
    st.markdown("#### Directed label-transition network")
    st.caption(
        "An edge A → B means consecutive events in the same case carry different "
        "recorded labels. This is a categorical routing proxy, not proof of a verified "
        "team/person handoff or responsibility transfer."
    )
    network_candidates = [
        column for column in ["org:group", "org:resource"] if column in frame.columns
    ]
    if not network_candidates:
        st.info("This upload has no org:group or org:resource field for network analysis.")
    else:
        default_network_index = (
            network_candidates.index("org:group")
            if "org:group" in network_candidates else 0
        )
        network_col = st.selectbox(
            "Network label field",
            network_candidates,
            index=default_network_index,
            key="network_label_field",
        )
        st.caption(
            "The group label is the preferred starting point. Resource labels are "
            "not verified unique human identities and must not be used for employee ranking."
        )
        try:
            preliminary_network = build_label_transition_network(
                frame, case_col, network_col, time_col, min_edge_cases=1
            )
            edge_data = preliminary_network["edges"]
            if edge_data.empty:
                st.info("No unambiguous within-case label changes were found.")
            else:
                max_edge_cases = max(1, int(edge_data["case_count"].max()))
                min_edge_cases = st.slider(
                    "Minimum distinct cases per displayed edge",
                    min_value=1,
                    max_value=max_edge_cases,
                    value=min(5, max_edge_cases),
                    key="network_min_edge_cases",
                )
                network_result = build_label_transition_network(
                    frame, case_col, network_col, time_col,
                    min_edge_cases=min_edge_cases,
                )
                diagnostics = network_result["diagnostics"]
                metric_cols = st.columns(4)
                metric_cols[0].metric(
                    "Observed label changes", f"{diagnostics['label_change_pairs']:,}"
                )
                metric_cols[1].metric(
                    "Cases with changes", f"{diagnostics['cases_with_label_changes']:,}"
                )
                metric_cols[2].metric(
                    "Ambiguous pairs excluded",
                    f"{diagnostics['ambiguous_timestamp_pairs']:,}",
                )
                metric_cols[3].metric(
                    "Network edges retained", f"{diagnostics['edges_retained']:,}"
                )
                st.caption(
                    f"{diagnostics['missing_label_pairs']:,} adjacent pairs had a missing "
                    f"label; {diagnostics['unchanged_label_pairs']:,} retained pairs had "
                    "no label change. Pairs touching same-case timestamp ties are excluded."
                )

                display_edges = network_result["edges"]
                display_edges = display_edges[
                    display_edges["case_count"] >= min_edge_cases
                ].head(30)
                st.markdown("**Most frequent directed transitions**")
                st.dataframe(display_edges, use_container_width=True, hide_index=True)

                graph = nx.DiGraph()
                for row in display_edges.itertuples(index=False):
                    graph.add_edge(
                        row.from_label, row.to_label, case_count=int(row.case_count)
                    )
                if graph.number_of_edges():
                    positions = nx.spring_layout(
                        graph, seed=42, weight="case_count"
                    )
                    edge_x, edge_y = [], []
                    for source, target in graph.edges():
                        x0, y0 = positions[source]
                        x1, y1 = positions[target]
                        edge_x.extend([x0, x1, None])
                        edge_y.extend([y0, y1, None])
                    figure = go.Figure()
                    edge_arrows = []
                    for source, target in graph.edges():
                        x0, y0 = positions[source]
                        x1, y1 = positions[target]
                        edge_arrows.append(dict(
                            x=x1, y=y1, ax=x0, ay=y0,
                            xref="x", yref="y", axref="x", ayref="y",
                            showarrow=True, arrowhead=3, arrowsize=1,
                            arrowwidth=1,
                        ))
                    figure.add_trace(go.Scatter(
                        x=edge_x, y=edge_y, mode="lines",
                        line=dict(width=1.2), hoverinfo="none",
                        showlegend=False,
                    ))
                    node_table = network_result["nodes"].set_index("label")
                    node_labels = list(graph.nodes())
                    node_x = [positions[node][0] for node in node_labels]
                    node_y = [positions[node][1] for node in node_labels]
                    hover = []
                    for node in node_labels:
                        if node in node_table.index:
                            stats = node_table.loc[node]
                            hover.append(
                                f"{node}<br>Weighted in: {int(stats['weighted_in_degree'])}"
                                f"<br>Weighted out: {int(stats['weighted_out_degree'])}"
                                f"<br>PageRank: {stats['pagerank']:.4f}"
                            )
                        else:
                            hover.append(str(node))
                    figure.add_trace(go.Scatter(
                        x=node_x, y=node_y, mode="markers+text",
                        text=node_labels, textposition="top center",
                        hovertext=hover, hoverinfo="text",
                        marker=dict(size=14), showlegend=False,
                    ))
                    figure.update_layout(
                        height=620, margin=dict(l=20, r=20, t=20, b=20),
                        xaxis=dict(visible=False), yaxis=dict(visible=False),
                        annotations=edge_arrows,
                    )
                    st.plotly_chart(figure, use_container_width=True)
                st.markdown("**Network node metrics**")
                st.dataframe(
                    network_result["nodes"].head(30),
                    use_container_width=True,
                    hide_index=True,
                )
                st.caption(
                    "PageRank and betweenness describe the filtered label network only. "
                    "They are not measures of employee performance, workload, or service quality."
                )
        except Exception as network_error:
            st.error(f"Network analysis could not be prepared: {network_error}")


with tab_bottleneck:
    st.markdown("#### Last recorded status by case")
    st.caption("This shows the last event observed in each trace. It is not automatically a confirmed incident outcome or proof that a case remained unresolved.")
    lifecycle_col = "lifecycle:transition" if "lifecycle:transition" in frame.columns else None
    if lifecycle_col:
        terminal_profile = last_recorded_status_profile(
            frame, case_col, lifecycle_col, time_col, activity_col
        )
        if not terminal_profile.empty:
            incall_rows = terminal_profile[terminal_profile["last_status"] == "In Call"]
            incall_cases = int(incall_rows["cases"].sum())
            incall_share = float(incall_rows["share"].sum())
            metric_cols = st.columns(2)
            metric_cols[0].metric("Cases whose last status is In Call", f"{incall_cases:,}")
            metric_cols[1].metric("Share of all cases", f"{incall_share:.1%}")
            st.dataframe(terminal_profile, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("#### Resolved → Closed inter-event gaps")
        st.caption("The gap is the time between adjacent Resolved and Closed status events. It is not verified status dwell time, active work time, or an SLA measure.")
        group_candidates = [c for c in ["impact", "product"] if c in frame.columns]
        if group_candidates:
            pair_details = lifecycle_pair_details(
                frame, case_col, lifecycle_col, time_col,
                "Resolved", "Closed", group_candidates
            )
            if not pair_details.empty:
                metric_cols = st.columns(4)
                metric_cols[0].metric("Adjacent pairs", f"{len(pair_details):,}")
                metric_cols[1].metric("Distinct cases", f"{pair_details['case_id'].nunique():,}")
                metric_cols[2].metric("Median gap", f"{pair_details['interevent_hours'].median():.1f} hours")
                metric_cols[3].metric("At least 6 days", f"{(pair_details['interevent_hours'] >= 144).mean():.1%}")

                for group_col in group_candidates:
                    st.markdown(f"**Breakdown by {group_col}**")
                    grouped = grouped_lifecycle_gap_summary(
                        pair_details, group_col, min_pairs=30
                    ).head(15)
                    if not grouped.empty:
                        st.dataframe(grouped, use_container_width=True, hide_index=True)
                    else:
                        st.info(f"No {group_col} categories meet the 30-pair reporting threshold.")
            else:
                st.info("No adjacent Resolved → Closed status pairs were found.")
        else:
            st.info("This upload has no impact or product field for stratified analysis.")
    else:
        st.info("The lifecycle:transition field is required for this investigation.")


with tab_statistical:
    st.markdown("#### Case-level statistical validation")
    st.caption("One row per incident: repeated Resolved → Closed pairs are reduced to the case median before inference. The six-day cut-off is exploratory, not a documented SLA.")
    lifecycle_col = "lifecycle:transition" if "lifecycle:transition" in frame.columns else None
    if lifecycle_col and {"product", "impact"}.issubset(frame.columns):
        details = lifecycle_pair_details(
            frame, case_col, lifecycle_col, time_col,
            "Resolved", "Closed", ["product", "impact"]
        )
        if details.empty:
            st.info("No adjacent Resolved → Closed pairs were found.")
        else:
            try:
                case_data = build_case_level_gap_dataset(details)
                c1, c2, c3 = st.columns(3)
                c1.metric("Cases in analysis", f"{len(case_data):,}")
                c2.metric("Median case-level gap", f"{case_data['median_gap_hours'].median():.1f} hours")
                c3.metric("Cases with gap ≥ 6 days", f"{case_data['long_gap'].mean():.1%}")
                st.markdown("**Case-level analysis dataset**")
                st.dataframe(case_data, use_container_width=True, hide_index=True)

                impact_data = case_data[case_data["impact_group"].isin(["Low", "Medium", "High"])]
                impact_test = kruskal_group_comparisons(impact_data, "impact_group")
                product_test = kruskal_group_comparisons(case_data, "product_group")
                test_rows = [
                    {"Grouping": "Impact (Low / Medium / High)", **impact_test},
                    {"Grouping": "Product (top 12 + pooled Other)", **product_test},
                ]
                st.markdown("**Kruskal–Wallis group comparisons**")
                st.dataframe(pd.DataFrame(test_rows), use_container_width=True, hide_index=True)
                st.caption("Epsilon-squared is an effect-size estimate. Statistical significance does not imply operational importance or causality.")

                st.markdown("**Exploratory adjusted logistic model**")
                try:
                    model, odds_table, fitted_data = fit_gap_risk_model(case_data)
                    st.write(f"Model observations: {int(model.nobs):,} · HC3 robust standard errors · outcome: case median gap ≥ 144 hours")
                    product_reference = fitted_data["product_reference"].iloc[0]
                    impact_reference = fitted_data["impact_reference"].iloc[0]
                    st.dataframe(odds_table, use_container_width=True, hide_index=True)
                    st.caption(f"Reference categories: {product_reference} products / {impact_reference} impact. Impact groups below the minimum sample size are excluded. Product categories were selected exploratorily; confounding and post-selection remain.")
                except Exception as model_error:
                    st.warning(f"Model not fitted: {model_error}")
            except Exception as analysis_error:
                st.error(f"Statistical analysis could not be prepared: {analysis_error}")
    else:
        st.info("Statistical validation requires lifecycle:transition, product and impact columns.")


with tab_predictive:
    st.markdown("#### Early incident risk monitoring")
    st.caption("Uses only first-event attributes to estimate whether the recorded trace will span at least six days. This is not a prediction of verified resolution time.")
    try:
        early_data = build_early_case_dataset(frame, case_col, activity_col, time_col)
        if early_data.empty:
            st.info("No cases with at least two valid timestamped events were available.")
        else:
            st.write("Eligible cases:", f"{len(early_data):,}")
            st.write("Observed long-span rate:", f"{early_data['long_observed_span'].mean():.1%}")
            model, predictive_metrics, split_info, scored_cases = fit_early_risk_model(early_data)
            st.markdown("**Chronological holdout evaluation**")
            st.write(
                f"Training cases: {split_info['train_cases']:,} · "
                f"Test cases: {split_info['test_cases']:,}"
            )
            st.write(
                f"Training period ends: {split_info['train_end']} · "
                f"Test period starts: {split_info['test_start']}"
            )
            st.dataframe(predictive_metrics, use_container_width=True, hide_index=True)
            st.caption(
                "The earliest 80% of cases train the model; the latest 20% are held out. "
                "All preprocessing is fitted on training data. Metrics describe this one historical split only."
            )
            st.markdown("**Highest-scored cases in the holdout period**")
            st.dataframe(
                scored_cases.sort_values("risk_score", ascending=False).head(25),
                use_container_width=True,
                hide_index=True,
            )
            st.warning(
                "Risk scores are research signals, not automated decisions. The target is observed trace span, "
                "which may be right-censored or incomplete. Confirm that first-event product/impact fields were "
                "available at intake before using them operationally."
            )
    except Exception as predictive_error:
        st.info(f"Predictive model not fitted for this upload: {predictive_error}")

with tab_quality:
    st.markdown("#### Validation notes")
    for note in summary["notes"]:
        st.write(f"- {note}")
    st.dataframe(summary["quality_frame"], use_container_width=True, hide_index=True)
    st.download_button("Download validation summary (CSV)", summary["quality_frame"].to_csv(index=False), "orbit_validation_summary.csv", "text/csv")

with st.expander("Preview uploaded records"):
    st.dataframe(frame.head(100), use_container_width=True)
