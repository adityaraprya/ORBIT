# ORBIT
### Operational Resilience, Bottleneck Intelligence & Transformation Analytics

ORBIT is a research-led analytics platform for understanding incident-management operations through real-world process event data. The initial case study uses the **BPI Challenge 2013 — Incident Management** event log, originating from Volvo IT Belgium's VINST system.

> **Evidence-first principle:** ORBIT reports only findings supported by the supplied event log. It does not fabricate records, infer employee identities, or claim financial ROI without cost and intervention evidence.

## Research objective

Identify workflow patterns associated with incident delays, repeated handoffs, escalation, and process variation, then translate validated findings into operational improvement hypotheses.

## Initial research questions

1. Where does elapsed case time accumulate?
2. Which activities and transitions are associated with long-running cases?
3. How frequently do cases move between teams or resources?
4. Which process variants differ from common paths?
5. Can early event patterns help flag cases at risk of long resolution times?

The event-log schema and semantics have been validated; phase-wise methods and limitations are documented in `docs/reports/`.

## Data source

- **BPI Challenge 2013 — Incidents**
- Organization: Volvo IT Belgium (VINST incident management)
- Dataset DOI: [10.4121/uuid:500573e6-accc-4b0c-9576-aa5468b10cee](https://doi.org/10.4121/uuid:500573e6-accc-4b0c-9576-aa5468b10cee)
- Challenge page: https://ais.win.tue.nl/bpi/2013/challenge.html

Download the official archive from the challenge page. Place the original, unmodified files under `data/raw/`. Do not commit restricted or unnecessarily large source files to GitHub; follow the dataset's license and terms.

## Features in this first release

- CSV and XES/XES.GZ event-log upload
- Interactive case, activity and timestamp column mapping
- Case/event/activity counts
- Activity frequency and directly-following transition summaries
- Lifecycle/status transition analysis kept separate from activity transitions
- Distinct case counts and adjacent-event timestamp-gap summaries for status pairs
- Product/impact stratification of Resolved → Closed inter-event gaps
- Case-level statistical validation using one median gap per incident
- Kruskal–Wallis group comparisons with effect-size estimates
- Exploratory adjusted logistic regression with HC3 robust standard errors
- Leakage-aware early-risk modelling using first-event attributes and a chronological holdout
- Logistic regression compared with a prior-probability baseline; ROC AUC, average precision, balanced accuracy, precision, recall, F1 and Brier score
- Last-recorded-status profiling with activity/status kept distinct
- Case-level first-to-last event spans (elapsed time, not active handling time)
- Ordered process-variant frequency analysis
- Categorical resource/group label-change proxies with interpretation guardrails
- Directed group/resource transition networks with case-weighted edges, PageRank and betweenness metrics
- Timestamp-tie exclusion and missing-label safeguards for network transitions
- Missing-field, timestamp-parse and exact-duplicate checks
- Downloadable validation summary

## Live dashboard

**Deployed application:** [https://adityaorbit.streamlit.app/](https://adityaorbit.streamlit.app/) (deployment URL supplied by the project owner). The owner-provided screenshots confirm successful dataset upload, expected overview counts, rendering of the Event flow tab, and the `org:group` Network analysis at edge thresholds 1 and 5. Remaining tabs still require smoke testing; see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for deployment and verification details.

## Architecture

- **Ingestion & validation:** CSV/XES loading, schema inspection, timestamp and case checks.
- **Process analytics:** case durations, activity frequencies, transitions, handoffs and variants.
- **Statistics:** descriptive analysis and appropriately scoped comparisons.
- **Predictive analytics:** optional, only after defining a leakage-safe target and validating sample suitability.
- **Dashboard:** Streamlit interface for exploring uploaded event logs.

## Quick start

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Upload a CSV or XES event log in the dashboard, or use the CLI audit:

```bash
python -m orbit.ingestion.audit --input path/to/event_log.csv
```

For CSV input, the audit currently expects configurable case, activity, and timestamp columns. The dashboard allows selecting them interactively.

## Repository layout

```text
ORBIT/
├── app.py                         # Streamlit dashboard entry point
├── orbit/
│   ├── ingestion/
│   │   ├── loader.py              # CSV and XES event-log loading
│   │   └── audit.py               # Command-line data-quality audit
│   └── analytics/
│       ├── summary.py             # Dataset summary and quality metrics
│       ├── process.py              # Case, variant and lifecycle analysis
│       ├── statistics.py           # Case-level statistical validation
│       ├── predictive.py           # Leakage-aware early-risk modelling
│       └── network.py               # Directed label-transition networks
├── data/
│   ├── raw/                        # Original source files (not committed)
│   ├── interim/                    # Intermediate processing outputs
│   ├── processed/                  # Analysis-ready datasets
│   └── quality_reports/            # Generated validation reports
├── docs/
│   ├── data_dictionary/
│   │   └── BPI_2013_INCIDENTS.md
│   ├── reports/
│   │   ├── PHASE_1_DATA_VALIDATION.md
│   │   ├── PHASE_2_LIFECYCLE_ANALYSIS.md
│   │   ├── PHASE_3_BOTTLENECK_INVESTIGATION.md
│   │   ├── PHASE_4_STATISTICAL_VALIDATION.md
│   │   ├── PHASE_5_PREDICTIVE_MONITORING.md
│   │   ├── PHASE_6_NETWORK_ANALYSIS.md
│   │   └── PHASE_7_FINAL_VALIDATION.md
│   ├── DATA_DICTIONARY.md
│   ├── PROJECT_CHARTER.md
│   └── DEPLOYMENT.md
├── tests/
│   ├── test_summary.py
│   ├── test_process.py
│   ├── test_statistics.py
│   ├── test_predictive.py
│   ├── test_network.py
│   └── test_loader.py
├── .github/workflows/ci.yml        # Automated test workflow
├── .streamlit/config.toml          # Streamlit theme and server config
├── .devcontainer/devcontainer.json # Development-container settings
├── requirements.txt                # Python dependencies
├── runtime.txt                     # Deployment Python runtime
├── pytest.ini                      # Pytest configuration
├── .gitignore
└── LICENSE
```

**Directory guide**

- `orbit/ingestion/` handles source loading and initial data-quality checks.
- `orbit/analytics/` contains reusable process, statistical and predictive analysis functions.
- `data/` separates raw, interim, processed and quality-report outputs. The source event log is intentionally not stored in the repository.
- `docs/` contains project governance, data definitions, deployment instructions and phase-wise research reports.
- `tests/` contains automated tests for the analytics modules.
- `.github/workflows/` runs the project test suite on GitHub Actions.

## Current status

**Phase 7 implementation completed and the Streamlit deployment is undergoing screenshot-based smoke testing. GitHub Actions run #81 completed successfully; run #67 previously passed all 26 tests, including plain-XES, gzip-XES, and CSV ingestion regression tests. Owner-provided screenshots confirm upload, overview counts, Event flow rendering, and Network analysis results at thresholds 1 and 5. Case performance, Categorical changes, Bottleneck investigation, Statistical validation, Predictive monitoring, and Data quality remain to be checked.** XES/XES.GZ ingestion now explicitly returns a pandas DataFrame, gzip decompression is handled by ORBIT, and dedicated loader regression tests cover XES, compressed XES, CSV, and upload cursor preservation. Deployment instructions are documented; the project owner has supplied the live Streamlit URL and screenshots for the completed Event flow and Network analysis checks. Remaining tabs still require smoke testing. See [Phase 7 Final Validation](docs/reports/PHASE_7_FINAL_VALIDATION.md).

**Phase 6 network analysis completed, including empirical execution.** The uploaded official XES log yielded 9,454 adjacent `org:group` label changes across 3,820 cases and 2,463 distinct directed edges. The most frequent transition was `G96 → G97` across 251 cases. At the dashboard's default five-case threshold, the group network contains 332 edges and 218 labels. Centrality rankings are threshold-sensitive, and `org:group` / `org:resource` semantics are not independently verified; these are handoff proxies, not confirmed team transfers. The report includes the source-file SHA-256, full methodology, results, sensitivity analysis and limitations: [Phase 6 Network Analysis](docs/reports/PHASE_6_NETWORK_ANALYSIS.md).

**Phase 5 predictive monitoring design implemented.** The predictive workflow uses first-event features only, excludes post-event and final-state fields, and evaluates a logistic model on a chronological holdout against a prior-probability baseline. Its target is observed first-to-last trace span, not verified resolution time; no model performance claim is made until run against the official log and trace-completeness assumptions are validated. See [Phase 5 Predictive Monitoring](docs/reports/PHASE_5_PREDICTIVE_MONITORING.md).

**Phase 4 statistical validation implemented.** The supplied BPI 2013 incident log was validated (7,554 cases; 65,533 events), and the report is published at [Phase 1 Data Validation](docs/reports/PHASE_1_DATA_VALIDATION.md). Lifecycle/status transition analysis is documented in [Phase 2 Lifecycle Analysis](docs/reports/PHASE_2_LIFECYCLE_ANALYSIS.md). Product/impact stratification and trace-ending investigation are documented in [Phase 3 Bottleneck Investigation](docs/reports/PHASE_3_BOTTLENECK_INVESTIGATION.md). Case-level statistical comparisons and exploratory adjusted logistic modelling are documented in [Phase 4 Statistical Validation](docs/reports/PHASE_4_STATISTICAL_VALIDATION.md).

The source log is not committed to this repository. The dashboard requires the official event log to be uploaded for dataset-level results. These analyses do not establish active work time, verified team/person handoffs, causality, current operational performance, or ROI. Automated tests are included; check the latest GitHub Actions run before claiming a clean build.

## Planned phases

1. Data acquisition, provenance and validation
2. Data engineering and event-log preparation
3. Exploratory and process analysis
4. Statistical investigation
5. Leakage-aware predictive monitoring design and chronological evaluation
6. Network and handoff analysis — implementation and empirical analysis complete
7. Final dashboard validation and deployment — implementation complete; hosted smoke testing in progress

## Responsible interpretation

- Elapsed case time is not the same as active handling time.
- A resource label is not proof of a unique human identity or workload.
- Correlation and process association do not establish causation.
- ROI and hours saved require independently supported cost, staffing, and intervention assumptions.
- Sample limitations and data-quality exclusions must be reported.

## License

The ORBIT source code is licensed under the MIT License (see [LICENSE](LICENSE)). This does not change the license or terms applying to the third-party dataset.


The owner-provided live screenshots also verify the Network analysis tab at minimum 5 distinct cases per edge: 332 retained edges, D4 PageRank 0.0616 and betweenness 0.0638, and G97 PageRank 0.0493. These match the Phase 6 validated results. The threshold-1 view also matches the validated 2,463-edge result and G97 PageRank 0.0702. Screenshot-based verification is complete for Event flow and Network analysis; other tabs remain to be checked.