# Phase 5 — Predictive Monitoring Design and Leakage Controls

## Objective

Phase 5 introduces a cautious early-risk modelling workflow. It asks whether information available at the first recorded event can help flag cases that later exhibit a long **observed trace span**. It does not claim to predict a verified incident resolution time.

## Target definition

For each case with at least two valid timestamped events:

- Start: timestamp of the first recorded event.
- End: timestamp of the last recorded event in the supplied trace.
- Target: observed first-to-last span of at least 144 hours (six days).

This is an observable property of the exported trace, not necessarily actual time-to-resolution. Traces may be incomplete or right-censored, and the six-day threshold is exploratory rather than a documented SLA. Single-event cases are excluded because their observed span is zero by construction and provides no meaningful duration evidence.

## Leakage controls

The modelling dataset is constructed from the first recorded event only. Eligible predictors are:

- First activity label.
- First lifecycle/status label, when present.
- Product and impact values as recorded on the first event, when present.
- First-event month, weekday and hour.

The model deliberately excludes final status, last-event timestamp, event count, total observed duration, later resource/group changes, Resolved → Closed gaps, and any attribute calculated using future events. Product and impact are included only as first-event snapshots; their operational availability at incident intake should still be confirmed with the source-system owner.

## Evaluation design

- Cases are ordered by first-event timestamp.
- Earliest 80% form the training partition; latest 20% form a chronological holdout.
- Imputation and one-hot encoding are fitted inside a scikit-learn pipeline on training data only.
- A logistic-regression baseline is compared with a prior-probability dummy baseline.
- Reported metrics include ROC AUC, average precision, balanced accuracy, precision, recall, F1 and Brier score.
- The test partition is not used for feature selection or model tuning.

A chronological split is more informative than a random split for this historical process log, although a single holdout does not establish generalization to another organization or a current operating environment.

## Interpretation guardrails

1. **Observed trace span is not verified resolution time.** Confirm trace completeness and incident closure semantics before treating the target as an operational outcome.
2. **First-event availability must be checked.** A field present on the first exported event may still have been populated retrospectively in the source system.
3. **Historical drift is likely.** The log covers 2010–2012. Its patterns should not be assumed to represent current workflows.
4. **No causal claims.** Model scores are associations useful for triage research, not evidence that a feature causes long duration.
5. **No automatic intervention.** Risk scores should be reviewed by an analyst and monitored for false positives, false negatives and subgroup performance.
6. **No performance claim without data execution.** The repository provides a reproducible modelling pipeline; metrics must be generated from the official event log and reported with the exact split and sample counts.

## Implementation

- Feature engineering and modelling: `orbit/analytics/predictive.py`
- Unit tests: `tests/test_predictive.py`
- Dashboard: Predictive monitoring tab in `app.py`

The dashboard requires an uploaded event log and reports a model only when the chronological split contains sufficient cases and both target classes in training.