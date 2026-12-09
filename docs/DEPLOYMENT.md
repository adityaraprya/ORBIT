# Deployment and Live Verification — Streamlit Community Cloud

## Live application

The project owner supplied this deployed URL: [https://adityaorbit.streamlit.app/](https://adityaorbit.streamlit.app/). The URL is recorded here as the deployment address; successful browser-level operation has not yet been independently verified.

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

A live application URL has been supplied by the project owner. The remaining release check is a browser-level smoke test. Open the URL, upload the official BPI incident `.xes.gz` file, confirm 7,554 cases and 65,533 events, and inspect all eight tabs for rendering errors. Record any exception messages and verify the predictive and statistical tabs complete without errors. Do not treat the app as verified solely because the URL resolves.

See [Phase 7 — Final Validation and Deployment Readiness](reports/PHASE_7_FINAL_VALIDATION.md) for the validation scope and remaining checks.
