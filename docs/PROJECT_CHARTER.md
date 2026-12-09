# ORBIT — Project Charter

## Purpose
Build an evidence-based process intelligence platform using a public incident-management event log.

## Primary source
BPI Challenge 2013 — Incidents, associated with Volvo IT Belgium's VINST incident-management system. Source and license terms must be checked against the official dataset record before redistribution.

## Scope
- Validate event-log structure, identifiers, activities, timestamps and resources.
- Reconstruct case sequences and quantify process variants.
- Examine elapsed time, waiting proxies, transitions and handoffs where supported by fields.
- Explore statistical and predictive approaches only when assumptions and target definitions are defensible.
- Publish transparent visual analysis and limitations.

## Out of scope until supported by evidence
- Actual labor utilization or active handling time.
- Causal claims about process changes.
- Financial ROI, savings, or productivity uplift.
- Employee-level performance rankings or identity inference.

## Acceptance criteria for Phase 1
1. Record dataset provenance and source-file checksums.
2. Identify the authoritative incident log and its schema.
3. Verify case/event counts against the downloaded files.
4. Profile missingness, duplicate events, timestamp parsing and chronology.
5. Document exclusions without silently deleting source records.
6. Produce a reproducible machine-readable audit.

## Research integrity
All results must be generated from source data with reproducible code. Synthetic examples, if ever introduced for software tests, must be explicitly labelled and must never be mixed with the research dataset.
