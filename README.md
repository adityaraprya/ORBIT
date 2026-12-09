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

The exact metrics and modelling targets will be finalized after validating the event-log schema and semantics.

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
- Missing-field, timestamp-parse and exact-duplicate checks
- Downloadable validation summary

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for Streamlit Community Cloud setup. A GitHub repository alone does not publish a hosted URL; deployment must be authorized from a Streamlit account.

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
│       └── predictive.py           # Leakage-aware early-risk modelling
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
│   │   └── PHASE_5_PREDICTIVE_MONITORING.md
│   ├── DATA_DICTIONARY.md
│   ├── PROJECT_CHARTER.md
│   └── DEPLOYMENT.md
├── tests/
│   ├── test_summary.py
│   ├── test_process.py
│   ├── test_statistics.py
│   └── test_predictive.py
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

**Phase 5 predictive monitoring design implemented.** The predictive workflow uses first-event features only, excludes post-event and final-state fields, and evaluates a logistic baseline on a chronological holdout against a prior-probability baseline. Its target is observed first-to-last trace span, not verified resolution time; no model performance claim is made until run against the official log and the trace-completeness assumptions are validated. See [Phase 5 Predictive Monitoring](docs/reports/PHASE_5_PREDICTIVE_MONITORING.md). **Phase 4 statistical validation implemented.** The supplied BPI 2013 incident log was validated (7,554 cases; 65,533 events), and the report is published at [docs/reports/PHASE_1_DATA_VALIDATION.md](docs/reports/PHASE_1_DATA_VALIDATION.md). Lifecycle/status transition analysis is documented in [docs/reports/PHASE_2_LIFECYCLE_ANALYSIS.md](docs/reports/PHASE_2_LIFECYCLE_ANALYSIS.md). The product/impact stratification and trace-ending investigation are documented in [docs/reports/PHASE_3_BOTTLENECK_INVESTIGATION.md](docs/reports/PHASE_3_BOTTLENECK_INVESTIGATION.md). Reusable code now calculates case elapsed spans, ordered process variants, categorical label-change proxies, status-pair gaps and last-recorded-status profiles. Phase 4 reduces repeated Resolved → Closed pairs to one median-gap observation per case, compares product and impact groups, and fits an exploratory adjusted logistic model. Findings and limitations are documented in [docs/reports/PHASE_4_STATISTICAL_VALIDATION.md](docs/reports/PHASE_4_STATISTICAL_VALIDATION.md). These analyses do not establish active work time, verified team handoffs, causality, current operational performance, or ROI. Automated tests are included; the latest GitHub Actions result must be checked before claiming a clean build.

## Planned phases

1. Data acquisition, provenance and validation
2. Data engineering and event-log preparation
3. Exploratory and process analysis
4. Statistical investigation
5. Leakage-aware predictive monitoring design and chronological evaluation
6. Network and handoff analysis
7. Dashboard, testing and research report

## Responsible interpretation

- Elapsed case time is not the same as active handling time.
- A resource label is not proof of a unique human identity or workload.
- Correlation and process association do not establish causation.
- ROI and hours saved require independently supported cost, staffing, and intervention assumptions.
- Sample limitations and data-quality exclusions must be reported.

## License

The ORBIT source code is licensed under the MIT License (see [LICENSE](LICENSE)). This does not change the license or terms applying to the third-party dataset.
