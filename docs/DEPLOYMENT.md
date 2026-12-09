# Deployment and Live Verification — Streamlit Community Cloud

## Live application

The project owner supplied this deployed URL: [https://adityaorbit.streamlit.app/](https://adityaorbit.streamlit.app/). Owner-provided screenshots verify dataset upload, expected overview counts, and all eight analysis tabs: Event flow, Case performance, Categorical changes, Network analysis, Bottleneck investigation, Statistical validation, Predictive monitoring and Data quality. This is screenshot-based verification, not an independent automated browser test.

## Deployment steps

1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Select **New app**.
3. Choose repository `adityaraprya/ORBIT`, branch `main`, and main file path `app.py`.
4. Deploy. Streamlit installs dependencies from `requirements.txt` and uses the Python version in `runtime.txt`.
5. After the app starts, upload the official BPI Challenge 2013 incident event log (`.xes` or `.xes.gz`).
6. Confirm that the overview reports the expected 7,554 cases and 65,533 events, then inspect each analysis tab for rendering errors.

## Data and security

The application does not bundle the third-party dataset. Do not commit credentials or restricted source data. The uploaded source file is processed in the application session; the repository contains code and aggregate research reports, not the raw event log.

## Release status and smoke test

A live application URL has been supplied by the project owner. An owner-provided browser screenshot confirms that the official `.xes.gz` file uploads successfully, the overview displays 7,554 cases, 65,533 events, 4 activities and 7,554 cases with valid timestamps, and the Event flow tab renders activity charts, lifecycle/status transitions and process variants. The displayed Resolved → Closed summary (5,704 adjacent pairs, 5,574 cases, 176.725-hour median gap) matches the validated analysis.

**Smoke-test status:** All eight dashboard tabs have been inspected in owner-provided screenshots. The Data quality tab reports the expected validation counts listed below. This is screenshot-based verification, not an independent automated browser test.

See [Phase 7 — Final Validation and Deployment Readiness](reports/PHASE_7_FINAL_VALIDATION.md) for the validation scope and remaining checks.


### Data quality — verified by owner screenshot

The Data quality view displays the following checks for the uploaded event log:

| Validation measure | Result | Meaning |
| --- | ---: | --- |
| Rows / events | 65,533 | Total uploaded event records |
| Missing case identifiers | 0 | Rows without a case key |
| Missing activity values | 0 | Rows without an activity |
| Unparseable timestamps | 0 | Timestamps that could not be parsed |
| Duplicate rows | 0 | Exact duplicate records; not automatically removed |

The page also states that case and event counts are distinct measures, exact duplicate rows are flagged rather than automatically deleted, and elapsed case duration must not be interpreted as active handling time. These displayed checks are consistent with the Phase 1 validation report.

### Network analysis — verified by owner screenshots

The owner-provided screenshots verify the `org:group` network view at minimum 5 distinct cases per edge. The dashboard shows 332 retained edges, and the node metrics include D4 PageRank 0.0616 / betweenness 0.0638 and G97 PageRank 0.0493, with G97 weighted in-degree 639 and weighted out-degree 432. These match the Phase 6 validation. A separate screenshot at threshold 1 showed 2,463 edges and G97 PageRank 0.0702, also matching the threshold-sensitivity results. The graph and node metrics table rendered. Verification is based on screenshots supplied by the project owner, not an automated browser test.