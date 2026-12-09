# Phase 6 — Directed Network and Handoff-Proxy Analysis

## Objective

Phase 6 adds a reproducible directed-network view of categorical label changes between consecutive events in the same incident case. It extends the earlier label-change counts into a network that describes how recorded labels connect across event traces.

The preferred field for the first analysis is `org:group`. `org:resource` can also be explored, but neither field is established as a verified team or unique human identity.

## Analytical unit and edge definition

The analytical unit is an adjacent pair of timestamped events within one case.

A directed edge **A → B** is counted only when:

1. Both events belong to the same case.
2. Both have valid timestamps and non-missing values for the selected label field.
3. Their order is unambiguous from timestamps.
4. The recorded label changes from A to B.

Repeated A → B transitions are retained as event observations. The edge table reports both the number of transition events and the number of distinct cases containing that transition.

## Timestamp-tie and missing-value controls

Events are sorted by case and parsed timestamp. If multiple events in one case share the same timestamp, any adjacent pair touching one of those tied events is excluded from the directed network because the event order cannot be established from timestamps alone.

Missing labels are retained while adjacent pairs are formed. A pair with a missing label is excluded; the implementation does not drop missing-label events first and accidentally connect the labels on either side.

Unchanged labels are counted separately and do not create self-loop edges. Diagnostics report adjacent pairs, ambiguous timestamp pairs, missing-label pairs, unchanged-label pairs, observed label changes, and cases with at least one change.

## Network measures

The implementation uses a directed NetworkX graph containing only labels that participate in at least one edge retained by the selected distinct-case threshold.

| Measure | Definition |
|---|---|
| Event count | Number of observed adjacent event pairs for a directed edge |
| Case count | Number of distinct cases containing that edge |
| In-degree / out-degree | Number of distinct incoming / outgoing neighboring labels |
| Weighted in-degree / out-degree | Sum of distinct-case edge counts entering / leaving a label |
| PageRank | Relative network prominence using distinct-case edge counts as weights |
| Betweenness | Share of shortest paths passing through a node, with inverse case count used as edge distance |

The dashboard can filter displayed network edges by a minimum number of distinct cases. Node centrality is calculated on that filtered graph. Results therefore depend on the selected label field and edge threshold; these settings must accompany any exported or reported interpretation.

## Dashboard delivery

The **Network analysis** tab allows the analyst to select `org:group` or `org:resource`, set a minimum distinct-case threshold, inspect the most frequent directed transitions, view a network diagram, and review node-level metrics.

The diagram displays up to the 30 most frequent retained edges to keep the view readable. The full edge table returned by the analytical function is not limited to those 30 display rows.

## Validation and reproducibility

- Reusable implementation: `orbit/analytics/network.py`
- Dashboard: `app.py`, Network analysis tab
- Unit tests: `tests/test_network.py`
- Test coverage includes directed edge counts, distinct-case counts, missing-label handling, timestamp ties, unchanged labels, edge thresholds, empty networks, and input validation.

Synthetic event logs are used only for software tests. They are not mixed with the BPI incident data and do not constitute research findings.

## Empirical status

**No dataset-level network metrics are reported in this repository phase report.** The raw BPI event log is intentionally not committed to GitHub, and the current analysis run requires the analyst to upload the official event log into the dashboard or run the analytics function against the locally held source file. The code is implemented, but network edge counts, centrality rankings, and empirical conclusions must be generated from that official file before they are reported.

## Interpretation guardrails

1. A label transition is a **handoff proxy**, not proof of a person-to-person or team-to-team transfer.
2. `org:group` is not confirmed as a stable team identifier; `org:resource` is not confirmed as a unique human identity.
3. Centrality measures describe the constructed categorical network, not employee performance, workload, service quality, influence in the real organization, or operational criticality.
4. Inter-event gaps are timestamp differences, not verified waiting time, status dwell time, or active handling time.
5. A frequent edge may reflect logging conventions, event granularity, case mix, or process structure.
6. No causal, SLA, staffing, productivity, cost, ROI, or hours-saved claims are supported by this network alone.

## Phase 6 decision

The directed network method, dashboard view, timestamp ambiguity controls, and automated tests are implemented. The phase is ready for empirical execution against the official BPI 2013 incident log. Operational interpretation remains pending source-semantic validation.
