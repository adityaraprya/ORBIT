# Phase 3 — Closure-Gap and Trace-Ending Investigation

**Dataset:** BPI Challenge 2013 — Incidents (Volvo IT Belgium / VINST)  
**Cases:** 7,554  
**Events:** 65,533  
**Analysis fields:** `case_id`, `lifecycle:transition`, `concept:name`, `time:timestamp`, `impact`, `product`

## Executive summary

Two patterns deserve follow-up, but neither should yet be labelled an operational bottleneck:

1. The adjacent `Resolved → Closed` status pair occurs 5,704 times across 5,574 cases. Its median inter-event gap is 176.725 hours (7.36 days), and 64.4% of these gaps are at least six days. Product-level results vary substantially.
2. 1,882 cases (24.9% of all cases) have `In Call` as their last recorded lifecycle/status. All 1,882 have `Completed` as their last `concept:name` activity, and their immediately preceding status is `In Progress`. This is a consistent event pattern, not proof that the incidents were unresolved.

## 1. Method and definitions

Events were sorted chronologically within each case using parsed `time:timestamp`.

- A **Resolved → Closed pair** is an adjacent pair of events where the first event has `lifecycle:transition = Resolved` and the next event in the same case has `lifecycle:transition = Closed`.
- The **inter-event gap** is the next event timestamp minus the Resolved event timestamp.
- A **last recorded status** is the lifecycle/status on the final timestamped event in a trace.
- `concept:name` (activity) and `lifecycle:transition` (status) remain separate attributes throughout.

The inter-event gap is not verified status dwell time, active handling time, customer waiting time, SLA breach duration, or employee work time. The final status in a trace is not necessarily a confirmed business outcome.

## 2. Resolved → Closed gap profile

| Measure | Result |
|---|---:|
| Adjacent Resolved → Closed event pairs | 5,704 |
| Distinct cases represented | 5,574 |
| Median inter-event gap | 176.725 hours (7.36 days) |
| 90th percentile | 183.919 hours (7.66 days) |
| Gaps under 24 hours | 2,016 (35.3%) |
| Gaps from 24 hours to under 6 days | 15 (0.3%) |
| Gaps of at least 6 days | 3,673 (64.4%) |

The concentration around approximately 7.3–7.7 days is consistent with a potentially systematic timing or closure convention. It does not, by itself, establish why the gap occurs. Source-system rules, event-generation semantics, and operational calendars must be checked before describing this as a delay.

## 3. Impact-level comparison

| Impact | Pairs | Cases | Median gap (hours) | Under 24h | At least 6 days |
|---|---:|---:|---:|---:|---:|
| Medium | 3,257 | 3,222 | 177.35 | 32.6% | 67.0% |
| Low | 2,195 | 2,104 | 175.48 | 41.3% | 58.6% |
| High | 249 | 245 | 177.84 | 18.5% | 81.1% |
| Major | 3 | 3 | 176.91 | 0.0% | 100.0% |

The median gaps are similar across the three adequately represented impact groups. High-impact pairs have a larger share of gaps at least six days, but this is a descriptive comparison. It is not adjusted for product, calendar time, repeated pairs within cases, or other case-mix differences. The Major group has only three pairs and should not be interpreted.

## 4. Product-level variation

The dataset contains 704 distinct product codes. The table below shows the 12 most frequent product codes among Resolved → Closed pairs, with a minimum threshold of 30 pairs.

| Product code | Pairs | Cases | Median gap (hours) | Under 24h | At least 6 days |
|---|---:|---:|---:|---:|---:|
| PROD424 | 640 | 605 | 14.53 | 58.0% | 42.0% |
| PROD660 | 267 | 267 | 180.21 | 2.2% | 97.8% |
| PROD383 | 205 | 205 | 181.75 | 1.5% | 98.5% |
| PROD253 | 197 | 190 | 172.30 | 43.7% | 56.3% |
| PROD698 | 124 | 121 | 174.02 | 48.4% | 51.6% |
| PROD267 | 101 | 99 | 174.31 | 36.6% | 63.4% |
| PROD494 | 91 | 88 | 13.70 | 56.0% | 44.0% |
| PROD455 | 82 | 76 | 177.60 | 20.7% | 79.3% |
| PROD235 | 78 | 77 | 8.39 | 83.3% | 16.7% |
| PROD542 | 77 | 75 | 180.39 | 24.7% | 64.9% |
| PROD236 | 76 | 76 | 15.47 | 55.3% | 43.4% |
| PROD607 | 69 | 69 | 178.85 | 1.4% | 98.6% |

The difference is material: for example, PROD424 has a median gap of 14.53 hours, while PROD660 and PROD383 have medians around 180–182 hours. Product codes are identifiers only; no product descriptions were supplied or inferred. These findings warrant source-owner validation of product-specific workflow or event-generation rules. They do not establish that a product causes slower closure.

## 5. Last recorded status: In Call

| Measure | Result |
|---|---:|
| Total cases | 7,554 |
| Cases whose last recorded status is In Call | 1,882 (24.9%) |
| All In Call status events in the log | 2,035 |
| Share of In Call events that are last in their trace | 92.5% |
| Last activity (`concept:name`) in these 1,882 cases | Completed (all cases) |
| Immediately preceding lifecycle/status | In Progress (all cases) |
| Median event count in these cases | 3 |
| Cases with exactly three events | 1,749 (92.9%) |

The original timestamp dates for the last recorded In Call events range from 1 May 2012 to 15 May 2012. Of these cases, 1,828 (97.1%) have their last event dated 1–4 May 2012. The full dataset contains events through 23 May 2012, so this cluster is not simply the final timestamp of the entire export.

### Interpretation

The repeated sequence and date concentration suggest that `In Call` may reflect a specific event/status convention or a distinct logging/extraction pattern. The source log alone does not establish which explanation is correct. In particular:

- Do not classify these 1,882 cases as unresolved or failed based only on the last recorded status.
- Do not interpret the `Completed` activity as proof that an incident was completed; it is a separate XES activity attribute.
- Confirm the meaning of `In Call`, `Completed`, and the trace extraction rules with source documentation or a data owner.
- Investigate whether these traces are intentionally short records, partial traces, or a separate process path.

## 6. Research decisions and next actions

1. **Keep Resolved → Closed as a candidate pattern, not a confirmed bottleneck.** Verify whether the approximately weekly gap is generated by an automated closure rule, business calendar, or another source-system convention.
2. **Prioritize product-specific validation.** Start with PROD424, PROD660, PROD383, PROD253 and PROD698 because they contribute the largest numbers of pairs and show different gap distributions. Obtain product descriptions and workflow definitions before naming operational causes.
3. **Resolve the In Call semantics.** Request source documentation for the status/activity relationship and determine why so many traces end with the same status during 1–4 May 2012.
4. **Use case-level statistical methods next.** Avoid treating repeated event pairs from one case as independent observations. For inferential comparisons, use one clearly defined observation per case or a clustered/repeated-measures approach, and account for product, impact and calendar time.
5. **Do not make causal, SLA, staffing, productivity, cost, ROI or hours-saved claims** without additional operational evidence.

**Phase 3 conclusion:** ORBIT has identified two high-value investigation leads: a near-weekly Resolved-to-Closed inter-event pattern with strong product-level variation, and a concentrated In Call trace-ending pattern. Both require source-semantic validation before operational recommendations are made.
