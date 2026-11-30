# SheetMind AI

Standalone hybrid AI spreadsheet-analysis platform. This repository includes the Streamlit deployment interface and the shared analytics/backend foundation.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deploy on Streamlit Community Cloud
1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Choose **Create app** and select `mustaf2007/sheetmind-ai`.
3. Select branch `main`.
4. Set the main file path to `streamlit_app.py`.
5. Deploy. The root `requirements.txt` supplies the app dependencies.

Never commit API keys or Streamlit secrets. The current Streamlit analyst uses deterministic, dataset-grounded tools and does not require an AI API key.

## Included capabilities
- CSV, XLSX, XLSM and XLS uploads, with workbook sheet selection.
- Dataset overview, column types, missingness and duplicate profiling.
- Column selection, text filtering and numeric exploration.
- Missing-value handling, duplicate removal, sort/filter and undo history.
- Deterministic question answering for supported analysis requests.
- CSV and XLSX export of the active working table.

## Important limitations
This is a deployment-ready Streamlit build, not yet a production-grade multi-tenant service. Workbook exports create a new flat table and do not preserve original formulas, styles, macros, charts or all worksheets. Transformations are session-scoped. Authentication, tenant isolation, file malware scanning, durable storage, audit logs, rate limiting, backups, security review and end-to-end/load testing are still required before sensitive or high-volume use. The optional LLM adapter in the FastAPI foundation is not connected to the Streamlit interface.

## Backend tests
```bash
cd backend
python -m pytest -q tests
```

## Repository structure
- `streamlit_app.py`: Streamlit application entrypoint.
- `backend/app/`: deterministic analytics, tool routing and API foundation.
- `backend/tests/`: backend unit tests.
- `frontend/`: React/Vite interface foundation.
- `docs/`: architecture, product scope, roadmap and test plan.
