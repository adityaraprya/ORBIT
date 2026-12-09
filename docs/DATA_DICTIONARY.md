# ORBIT Data Dictionary — BPI Challenge 2013 Incidents

## Source and analytical grain

The source is the BPI Challenge 2013 incident-management XES log associated with Volvo IT Belgium's VINST system.

- **Trace / case:** one incident process instance.
- **Event:** one recorded event within an incident trace.
- **Timestamp:** event timestamp recorded in the log.
- **Activity:** the XES `concept:name` event label.
- **Lifecycle/status:** the separate `lifecycle:transition` attribute.

The supplied archive contains 7,554 traces and 65,533 events. The field descriptions below are conservative interpretations of the XES attribute names and observed values, not claims about undocumented source-system implementation.

## Fields

| Field | Observed / inferred meaning | ORBIT handling |
|---|---|---|
| `case_id` | Trace identifier derived from the XES trace-level case concept name | Primary process-instance key |
| `concept:name` | Event activity label; observed values include Accepted, Completed, Queued and Unmatched | Activity sequence and directly-following analysis |
| `time:timestamp` | Timestamp associated with an event | Chronological ordering and elapsed-time calculations |
| `lifecycle:transition` | Separate lifecycle/status value; observed values include In Progress, Awaiting Assignment, Resolved, Closed and wait states | Status profiling; never substitute for activity name |
| `org:resource` | Categorical resource label associated with an event | May support label-change analysis; not assumed to be a unique person |
| `org:group` | Categorical organizational group label associated with an event | May support label-change analysis; not assumed to be a verified team identity |
| `org:role` | Role-related categorical attribute; missing on 6,950 events | Exclude from primary analysis until missingness and semantics are assessed |
| `resource country` | Country attribute associated with the resource | Descriptive only; verify coding and missingness before comparisons |
| `organization country` | Country attribute associated with the organization | Descriptive only; verify coding and missingness before comparisons |
| `organization involved` | Organization-related categorical attribute | Descriptive only; semantics require source documentation |
| `impact` | Impact-related incident attribute | Candidate stratification field; validate values and meaning first |
| `product` | Product-related incident attribute | Candidate stratification field; validate values and meaning first |

## Important semantic rules

1. `concept:name` and `lifecycle:transition` are distinct fields with different observed value sets. They must remain separate in charts, models and written interpretation.
2. A change in `org:group` or `org:resource` between consecutive events is a **categorical label-change proxy**. It does not prove a human handoff, team transfer, effort or responsibility change.
3. First-to-last event span measures elapsed calendar time between recorded events. It is not active handling time, labor time or time spent working.
4. A missing role value is not evidence that no role existed.
5. Do not rank individual resources or infer employee performance from resource labels.
6. Do not combine this incident log with other BPI Challenge 2013 logs unless case populations, field semantics and provenance are independently reconciled.

## Current analysis-ready field mapping

| ORBIT concept | Source field |
|---|---|
| Case identifier | XES trace identifier, exported as `case_id` |
| Activity | `concept:name` |
| Event timestamp | `time:timestamp` |
| Status / lifecycle | `lifecycle:transition` |
| Optional categorical label | `org:group` or `org:resource` |

## Known validation profile

- 7,554 cases / traces
- 65,533 events
- 4 distinct activity labels
- 1,440 distinct resource labels
- 649 distinct group labels
- 0 missing case identifiers, activity labels or timestamps in the parsed source
- 0 unparseable timestamps
- 0 exact duplicate event rows across the parsed event attributes
- `org:role` missing on 6,950 events

See [Phase 1 Data Validation Report](reports/PHASE_1_DATA_VALIDATION.md) for the full acquisition and quality profile.


## Network-analysis derivations

When `org:group` or `org:resource` is selected for Phase 6, ORBIT creates a directed label-transition edge only for an adjacent within-case event pair whose two labels are present, differ, and have an unambiguous timestamp order. Events participating in same-case timestamp ties are excluded from the network transition count. Missing-label events are not removed before pairing, so a transition is not inferred across a missing value.

- `event_count`: number of observed adjacent event pairs for a directed label transition.
- `case_count`: distinct cases containing that transition.
- `weighted_in_degree` / `weighted_out_degree`: sums of distinct-case edge counts.
- `pagerank`: PageRank using distinct-case counts as edge weights.
- `betweenness`: betweenness centrality using inverse distinct-case counts as edge distance.

These are descriptive properties of a categorical label network. They do not establish verified human/team handoffs, workload, performance, responsibility, or causal influence. See [Phase 6 Network Analysis](reports/PHASE_6_NETWORK_ANALYSIS.md).
