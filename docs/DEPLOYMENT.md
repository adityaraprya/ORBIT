# Deployment — Streamlit Community Cloud

## Deployment steps

1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Select **New app**.
3. Choose repository `adityaraprya/ORBIT`, branch `main`, and main file path `app.py`.
4. Deploy. Streamlit installs dependencies from `requirements.txt` and uses the Python version in `runtime.txt`.
5. After the app starts, upload the official BPI Challenge 2013 incident event log (`.xes` or `.xes.gz`).
6. Confirm that the overview reports the expected 7,554 cases and 65,533 events, then inspect each analysis tab for rendering errors.

## Data and security

The application does not bundle the third-party dataset. Do not commit credentials or restricted source data. The uploaded source file is processed in the application session; the repository contains code and aggregate research reports, not the raw event log.

## Release status

The project is deployment-prepared but is not claimed to be publicly hosted. Deployment requires the repository owner to authorize the app from their Streamlit account. After deployment, complete the browser-level smoke test described above.

See [Phase 7 — Final Validation and Deployment Readiness](reports/PHASE_7_FINAL_VALIDATION.md) for the validation scope and remaining checks.
