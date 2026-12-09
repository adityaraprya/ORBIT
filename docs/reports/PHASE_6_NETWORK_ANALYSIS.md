# Phase 6 — Directed Network and Handoff-Proxy Analysis

## Executive result

The Phase 6 network method was executed against the uploaded BPI Challenge 2013 Incidents XES log. The primary analysis uses `org:group` labels; `org:resource` is included as a secondary data-semantics diagnostic.

The group-label network contains repeated transitions between recorded labels. The most frequent directed transition is `G96 → G97`, observed in 251 distinct cases. At the dashboard's default minimum of five cases per edge, the graph contains 332 edges and 218 labels. `D4` and `G97` are prominent, but centrality rankings change with the edge threshold. This is a property of the constructed graph, not proof that the labels are teams or that real operational handoffs occurred.

## Source and reproducibility

- Source: uploaded `BPI_Challenge_2013_incidents.xes.gz` (BPI Challenge 2013 — Incidents).
- SHA-256: `6ec2136c607648608655802486df97a866f351668751b7ecbca51e1f8715d522`.
- Compressed file size: 1,322,247 bytes.
- Parsed traces/cases: 7,554.
- Parsed events: 65,533.
- Timestamp range (UTC): 2010-03-31 14:59:42 to 2012-05-22 23:22:25.
- Parsed event timestamps: no invalid values.
- `org:group`: 649 distinct labels, no missing event values.
- `org:resource`: 1,440 distinct labels, no missing event values.

The case and event totals match the earlier Phase 1 validation. The source log is not committed to the repository; the SHA-256 identifies the exact uploaded compressed file used for this run.

## Method

An edge **A → B** represents two consecutive timestamp-ordered events within the same case where the selected label changes from A to B.

- Events are ordered by case and timestamp.
- A pair is excluded if either event participates in a same-case timestamp tie.
- Missing labels are not dropped before pairing, so no edge is inferred across a missing event label.
- Unchanged labels are counted but do not create self-loop edges.
- Edge `event_count` counts observed adjacent pairs; `case_count` counts distinct cases containing the edge.
- PageRank uses distinct-case edge counts as weights.
- Betweenness uses inverse distinct-case edge count as edge distance.
- The dashboard default is a minimum of five distinct cases per displayed edge (or the maximum available if fewer than five).

No timestamp-tie pairs or missing-label pairs were found for either selected field in this source log. The safeguards remain necessary for other uploaded logs.

## Primary findings — `org:group`

Across all 57,979 adjacent within-case event pairs:

| Measure | Result |
|---|---:|
| Distinct group labels in source events | 649 |
| Adjacent pairs | 57,979 |
| Unchanged-label pairs | 48,525 |
| Label-change pairs | 9,454 (16.31%) |
| Cases with at least one label change | 3,820 of 7,554 (50.57%) |
| Distinct directed label edges | 2,463 |
| Same-case timestamp-tie pairs excluded | 0 |
| Missing-label pairs excluded | 0 |

The median inter-event gap for group-label changes is 0.0756 hours (about 4.5 minutes); the 90th percentile is 14.57 hours. These are gaps between event timestamps, not measured handoff duration or active handling time.

### Most frequent directed group-label transitions

| From → To | Transition events | Distinct cases | Median event gap (hours) |
|---|---:|---:|---:|
| G96 → G97 | 255 | 251 | 0.172 |
| S42 → S43 | 100 | 90 | 0.147 |
| G97 → G230 2nd | 91 | 83 | 0.190 |
| S42 → G146 2nd | 85 | 82 | 0.104 |
| D5 → D4 | 123 | 73 | 0.066 |
| G96 → G230 2nd | 75 | 73 | 0.174 |
| G96 → G92 | 65 | 62 | 0.048 |
| V32 2nd → V37 2nd | 74 | 60 | 838.190 |
| D4 → D5 | 92 | 57 | 0.028 |
| G96 → G22 2nd | 57 | 57 | 0.054 |

The `V32 2nd → V37 2nd` edge has a median event gap of about 34.9 days. Adjacent events can be far apart in time; the edge must not be interpreted as an immediate handoff.

### Network threshold sensitivity

Centrality is recalculated on the graph remaining after the minimum distinct-case edge threshold is applied.

| Minimum cases per edge | Retained edges | Nodes | Weakly connected components | Highest PageRank label |
|---:|---:|---:|---:|---|
| 1 | 2,463 | 628 | 5 | G97 (0.0702) |
| 5 | 332 | 218 | 19 | D4 (0.0616) |
| 10 | 160 | 117 | 14 | D4 (0.0754) |
| 25 | 49 | 40 | 8 | D4 (0.1280) |

At the dashboard's default threshold of five cases, the leading PageRank labels are:

| Label | PageRank | Betweenness | Weighted in-degree | Weighted out-degree |
|---|---:|---:|---:|---:|
| D4 | 0.0616 | 0.0638 | 328 | 328 |
| G97 | 0.0493 | 0.1160 | 639 | 432 |
| D5 | 0.0258 | 0.0100 | 121 | 136 |
| D1 | 0.0230 | 0.0003 | 52 | 51 |
| V37 2nd | 0.0220 | 0.0038 | 127 | 87 |

At threshold five, `G97` has the highest betweenness among these labels (0.1160), while `D4` has the highest PageRank (0.0616). The leading PageRank label differs between threshold one and threshold five. Centrality rankings are therefore descriptive and threshold-dependent; they are not absolute rankings of real teams or operational importance.

## Secondary diagnostic — `org:resource`

| Measure | Result |
|---|---:|
| Distinct resource labels in source events | 1,440 |
| Label-change pairs | 20,649 (35.61% of adjacent pairs) |
| Cases with at least one resource-label change | 5,602 of 7,554 (74.16%) |
| Distinct directed edges | 9,776 |
| Nodes in unfiltered transition graph | 1,435 |
| Weakly connected components | 2 |
| Edges retained at five cases | 671 |
| Nodes retained at five cases | 376 |

The `Siebel` resource label has 6,162 events across 5,333 cases. Of these events, 5,373 have `concept:name = Completed` and 5,373 have `lifecycle:transition = Closed`. This pattern makes the resource field's semantics especially important to verify before interpreting its network as person-to-person routing. The data do not prove whether `Siebel` is an application, system account, queue, or another resource convention.

Resource-level centrality is not used to rank named individuals in this report. Resource labels are not confirmed unique human identities, and centrality is not employee performance or workload.

## Interpretation

1. The event log contains 9,454 adjacent `org:group` label changes across 3,820 cases.
2. `G96 → G97` is the most frequently observed directed group-label transition by distinct case count (251 cases).
3. `D4` and `G97` are prominent in the default five-case network, but rankings depend on the edge threshold.
4. The five-case filter produces 19 weakly connected components. This is a property of the filtered label graph, not proof of disconnected real-world teams.
5. The resource field contains a highly frequent `Siebel` label whose event/status pattern requires semantic clarification before person-level or workflow-ownership interpretation.

## Limitations and prohibited conclusions

- `org:group` labels are not independently verified as stable team identities.
- `org:resource` labels are not independently verified as unique human identities.
- A categorical label change is a handoff proxy, not proof of an actual transfer of responsibility.
- Inter-event gaps are not verified wait time, status dwell time, SLA delay, or active work time.
- Centrality describes the constructed graph only; it does not measure employee performance, workload, quality, or causal influence.
- Product/group code meanings are not supplied by this event log and are not inferred here.
- No staffing, productivity, cost, ROI, hours-saved, or causal claims are supported by this analysis.

## Phase 6 decision

**Empirical execution completed.** The directed group-label network, threshold sensitivity, top transitions, and resource-field semantic warning have been calculated from the uploaded XES log. The dashboard and automated tests provide a repeatable method for exploring the same analysis. Before using these findings to recommend organizational changes, validate the meanings and stability of `org:group` and `org:resource` with the dataset owner or source documentation.
