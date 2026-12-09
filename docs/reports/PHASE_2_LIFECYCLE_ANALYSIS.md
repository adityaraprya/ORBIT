# Phase 2 — Lifecycle and Process Transition Analysis

**Source:** BPI Challenge 2013 — Incidents XES log supplied for ORBIT  
**Analytical unit:** adjacent event pairs within each incident case  
**Fields:** `case_id`, `lifecycle:transition`, `time:timestamp`

## 1. Method

For each case, events were sorted by parsed timestamp. The lifecycle/status value on each event was paired with the next event's lifecycle/status value in that same case. Counts are event-to-event transition observations, not necessarily unique incidents. The analysis retains same-status consecutive pairs as well as changes in status.

The elapsed gap is calculated as the timestamp of the next recorded event minus the timestamp of the current event. It is an **inter-event timestamp gap**, not proven status dwell time, customer waiting time, employee handling time, or active work time.

## 2. Overall transition profile

| Measure | Result |
|---|---:|
| Cases | 7,554 |
| Events | 65,533 |
| Adjacent within-case event pairs | 57,979 |
| Adjacent pairs where lifecycle/status changed | 49,331 |
| Cases with at least one observed status change | 7,553 |
| Distinct directed status-to-status pairs | 81 |
| Median inter-event timestamp gap | 0.169 hours |
| 90th percentile inter-event timestamp gap | 143.647 hours |

The event-pair count equals events minus cases because every case contributes one fewer adjacent pair than its event count, after the required fields are available.

## 3. Most frequent lifecycle/status transitions

| From status | To status | Transition events | Cases | Median inter-event gap (hours) |
|---|---|---:|---:|---:|
| Awaiting Assignment | In Progress | 10,700 | 4,485 | 0.716 |
| In Progress | Awaiting Assignment | 8,458 | 3,844 | 0.048 |
| In Progress | In Progress | 7,293 | 6,540 | 0.015 |
| Resolved | Closed | 5,704 | 5,574 | 176.725 |
| In Progress | Resolved | 4,038 | 3,811 | 0.058 |
| In Progress | Wait - User | 3,531 | 2,303 | 0.064 |
| Assigned | In Progress | 3,108 | 1,821 | 1.418 |
| In Progress | Assigned | 2,756 | 1,723 | 0.006 |
| In Progress | In Call | 2,017 | 2,017 | 0.077 |
| Wait - User | In Progress | 1,520 | 1,043 | 24.248 |
| Wait - User | Resolved | 1,423 | 1,377 | 67.361 |
| In Progress | Wait | 1,405 | 1,092 | 0.026 |

### Initial observations

- **Awaiting Assignment → In Progress** is the most frequent observed status transition (10,700 event pairs across 4,485 cases).
- **In Progress → Awaiting Assignment** is also common (8,458 event pairs across 3,844 cases), indicating that the recorded status sequence can return to the assignment-wait state. This is a descriptive observation, not proof of a process defect.
- **Resolved → Closed** has a much longer median inter-event gap (176.725 hours) than most high-volume pairs. This deserves a focused investigation of source-system closure conventions and timestamps before interpreting it as a delay.
- **Wait - User → In Progress** and **Wait - User → Resolved** show longer inter-event gaps than immediate operational status transitions. These are candidates for further case-level analysis, not measured customer waiting times.

## 4. Last recorded lifecycle/status per case

| Last recorded status | Cases | Share |
|---|---:|---:|
| Closed | 5,573 | 73.78% |
| In Call | 1,882 | 24.91% |
| Resolved | 90 | 1.19% |
| Wait - User | 3 | 0.04% |
| Wait - Implementation | 2 | 0.03% |
| In Progress | 2 | 0.03% |
| Cancelled | 1 | 0.01% |
| Assigned | 1 | 0.01% |

This is the **last status observed in the extracted log**, not a guaranteed business outcome. The substantial number of cases whose last recorded status is `In Call` means the extraction boundary and trace completeness should be investigated before treating these cases as unresolved or failed.

## 5. Interpretation guardrails

1. Lifecycle/status transitions are not activity transitions. `concept:name` remains a separate field.
2. Inter-event gaps do not identify how long a case remained in a status unless the source-system event semantics establish that relationship.
3. Repeated `In Progress → In Progress` records are retained; they may represent repeated status events rather than a status change.
4. Transition event counts and distinct case counts are different measures.
5. The last recorded status may reflect trace truncation or incomplete observation.
6. No causal, SLA-breach, productivity, cost, ROI, or employee-performance conclusion is made.

## 6. Next analytical questions

- Why do many traces end with `In Call`?
- Is the long `Resolved → Closed` timestamp gap a consistent system convention or does it vary by product, impact, or organization?
- Are `Wait - User` intervals associated with specific case characteristics after controlling for case mix?
- Do resource/group label changes coincide with longer event gaps, without assuming those labels prove human/team handoffs?

**Phase 2 decision:** Lifecycle/status transition analysis is implemented as a descriptive layer. The next step is to investigate trace completeness and case-level time distributions, then validate any candidate bottleneck against the source event semantics.
