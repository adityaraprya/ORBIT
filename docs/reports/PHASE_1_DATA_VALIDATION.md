# Phase 1 — Dataset Acquisition & Validation Report

**Source file:** `BPI Challenge 2013, incidents_1_all.zip`  
**Archive contents:** `BPI_Challenge_2013_incidents.xes.gz`, `DATA.xml`  
**Log description:** Log of Volvo IT incident management system  
**Source system:** VINST  
**Source organization:** Volvo IT  
**Metadata rights field:** Public  
**DOI in archive metadata:** `10.4121/10.4121/500573e6-accc-4b0c-9576-aa5468b10cee`

## 1. Acquisition result

The uploaded ZIP was readable and contained two files. The compressed XES file decompressed successfully and was parsed as XML. Archive metadata declares **7,554 traces** and **65,533 events**.

## 2. Independently computed structural checks

| Check | Result |
|---|---:|
| Parsed traces / cases | 7,554 |
| Parsed events | 65,533 |
| Distinct case identifiers | 7,554 |
| Distinct activity labels | 4 |
| Distinct resource labels | 1,440 |
| Distinct organizational group labels | 649 |
| Missing case identifiers | 0 |
| Missing activity labels | 0 |
| Missing timestamps | 0 |
| Unparseable timestamps | 0 |
| Exact duplicate event rows | 0 |
| Cases with nondecreasing event timestamps in file order | 7,554 / 7,554 |

**Result:** Parsed trace/event totals match archive metadata. No missing case IDs, activity names, or timestamps were found. No exact duplicate event rows were detected using the available event attributes. All cases had nondecreasing timestamps in their stored event order.

## 3. Time coverage and case-size profile

- Earliest event timestamp: **2010-03-31T14:59:42+00:00**
- Latest event timestamp: **2012-05-22T23:22:25+00:00**
- Mean events per case: **8.675**
- Median events per case: **6**
- Minimum events per case: **1**
- Maximum events per case: **123**
- Median first-to-last event span: **7.55 days**
- 90th percentile first-to-last event span: **22.56 days**

First-to-last event span is **elapsed calendar time**, not active work time or employee handling time.

## 4. Event attributes found

- `org:group`
- `resource country`
- `organization country`
- `org:resource`
- `organization involved`
- `org:role`
- `concept:name`
- `impact`
- `product`
- `lifecycle:transition`
- `time:timestamp`

### Activity label counts

- `Accepted`: 40,117
- `Completed`: 13,867
- `Queued`: 11,544
- `Unmatched`: 5

### Lifecycle / status counts

- `In Progress`: 30,239
- `Awaiting Assignment`: 11,544
- `Resolved`: 6,115
- `Closed`: 5,716
- `Wait - User`: 4,217
- `Assigned`: 3,221
- `In Call`: 2,035
- `Wait`: 1,533
- `Wait - Implementation`: 493
- `Wait - Vendor`: 313
- `Wait - Customer`: 101
- `Unmatched`: 5
- `Cancelled`: 1

## 5. Data-quality caveats

1. `org:role` is missing on **6,950 of 65,533 events**. This field needs an explicit missingness strategy before use.
2. Resource and group values are categorical labels. They do not establish unique human identity, effort, utilization, or performance.
3. Activity labels and lifecycle/status values are separate attributes; do not conflate them.
4. First-to-last event span is not active handling time.
5. The archive contains one XES log. Do not merge it with other BPI 2013 logs until their semantics and case populations have been established.

## 6. Phase 1 decision

**Accepted for controlled analytical exploration.** The event log parses cleanly and its structural counts match archive metadata. Before modelling, the next stage must document event semantics, define case-level outcomes, inspect status transitions, and test how event timestamps and organizational attributes should be interpreted.

No ROI, hours-saved, causal-impact, or employee-productivity claims can be derived from this validation alone.
