# BPI 2013 Incidents — Working Data Dictionary

This dictionary describes the fields observed in the supplied XES event log. Descriptions are deliberately conservative: a field name or category count does not establish a full business definition.

| Field | Observed role in the event log | Working interpretation / caution |
|---|---|---|
| `case_id` / trace concept name | Case key after XES trace extraction | Identifies an incident trace. Preserve as a string. |
| `concept:name` | Event activity | Activity labels observed: Accepted, Completed, Queued, Unmatched. Distinct from lifecycle status. |
| `time:timestamp` | Event timestamp | Event time. Parse with timezone awareness; retain original timezone information where possible. |
| `lifecycle:transition` | Event lifecycle/status attribute | Status-like values such as In Progress, Awaiting Assignment, Resolved, Closed, and wait states. Do not treat as the activity name. |
| `org:resource` | Resource label | 1,440 distinct labels. Not verified as unique people. |
| `org:group` | Organizational group label | 649 distinct categorical values. Not verified as stable team identities. |
| `org:role` | Role attribute | Missing in 6,950 events; assess missingness before use. |
| `impact` | Incident attribute | Preserve source values; business scale/meaning should be confirmed from source documentation. |
| `product` | Incident attribute | Preserve source values; do not assume product hierarchy without metadata. |
| `resource country` | Resource-related country attribute | Exact semantics require source documentation. |
| `organization country` | Organization-related country attribute | Exact semantics require source documentation. |
| `organization involved` | Organization-related attribute | Exact semantics require source documentation. |

## Analytical rules

1. Case, activity, timestamp, and lifecycle/status are separate concepts.
2. Sort events by case and timestamp before reconstructing event sequences.
3. A same-timestamp tie may require a documented tie-break rule; do not infer causal order from row order alone.
4. Resource/group changes may be counted as categorical change proxies, not verified staff/team handoffs.
5. First-to-last event span is elapsed time, not active work duration.
6. Retain original fields and document any normalized or derived columns.
