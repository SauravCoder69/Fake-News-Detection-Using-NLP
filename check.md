# Project files, workflow, and training data

## What runs when you open the app

The project has one local web server. FastAPI serves both the API and the HTML/CSS/JavaScript frontend; a separate frontend server is not required.

1. `fake_news_webapp/backend/main.py` starts FastAPI, creates/migrates the SQLite tables, registers API routes, and serves `frontend/`.
2. The browser loads `frontend/index.html`, `style.css`, and `script.js`.
3. The user submits a headline, article text, or URL. `script.js` sends it to `POST /api/analyze`.
4. `backend/routes/analysis.py` extracts article text from a URL when needed, combines headline and text, and calls the ML model, Groq analysis, and Google Fact Check service.
5. The result is saved to `fake_news_webapp/fake_news.db` and returned to the browser. History uses `/api/history`.

The app is currently running locally:

- Website: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Model and training data

- The web app loads the already-trained pipeline from `models/fake_news_model.pkl`. The path is set in `fake_news_webapp/backend/core/config.py`; `model_adapter/model_loader.py` loads it once, preprocesses submitted text, and makes predictions.
- CSV training data is **not loaded by the running web app**. The app only needs the saved `.pkl` model for ML predictions. It separately calls Groq and Google Fact Check when configured.
- `model.ipynb` documents training: combine fake/real articles, clean text, split into train/test sets, compare classifiers, fit a TF-IDF + classifier pipeline, evaluate it, and save it under `models/`.
- **Training notebook path mismatch:** the notebook tries to read `data/fake.csv` and `data/true.csv`, but the current `data/` folder contains `fake_news.csv`, `True.csv`, and `news.csv`. Therefore, rerunning the notebook as-is will fail at its CSV loading step unless the source paths/files are corrected.
- The project also contains both `fake_news.csv` and `news.csv` with the same reported file size; that alone does not prove they are identical. Check their contents/usage before deleting either.

## File-by-file purpose

### Project root

| File/folder | Purpose |
|---|---|
| `model.ipynb` | Notebook for dataset preparation, model comparison/training, evaluation, and model export. |
| `data/fake_news.csv`, `data/True.csv`, `data/news.csv` | Datasets/intermediate CSVs for training work; not read by the running web app. |
| `models/fake_news_model.pkl` | Trained ML pipeline consumed by the backend. Required unless `MODEL_PATH` points elsewhere. |
| `.venv/` | Local Python environment/dependencies; generated runtime folder, not project source. |
| `.vscode/settings.json` | Editor/workspace settings; not part of app runtime. |
| `check.md` | This project workflow and file-purpose guide. |

### `fake_news_webapp/`

| File/folder | Purpose |
|---|---|
| `backend/main.py` | FastAPI app, route registration, DB setup, and frontend static-file serving. |
| `backend/core/config.py` | Loads `.env` settings and resolves database/model paths and API keys. |
| `backend/database/db.py` | SQLAlchemy engine/session and SQLite column migration helper. |
| `backend/database/models.py` | Defines the saved analysis/history database record. |
| `backend/routes/analysis.py` | Main `/api/analyze` workflow: URL extraction, ML + AI + fact check, persistence, response formatting. |
| `backend/routes/history.py` | List, retrieve, and delete saved analysis records. |
| `backend/routes/prediction.py` | Standalone `/api/predict` ML-only endpoint. The current frontend does not call it. |
| `backend/routes/verification.py` | Standalone `/api/verify` fact-check endpoint. The current frontend does not call it directly; `/api/analyze` uses the same service. |
| `backend/schemas/request.py` | Pydantic request validation models used by routes. |
| `backend/schemas/response.py` | Response model definitions; currently not connected to routes via `response_model`. |
| `backend/services/url_service.py` | Fetches and extracts article text from public URLs. |
| `backend/services/groq_service.py` | Optional Groq-based explanation and claim analysis. |
| `backend/services/factcheck_service.py` | Optional Google Fact Check Tools lookup. |
| `model_adapter/model_loader.py` | Cleans submitted text, loads the saved pipeline, and maps its prediction to REAL/FAKE. |
| `frontend/index.html` | Dashboard, analyzer, and history page structure. |
| `frontend/script.js` | Page interactions and API calls; submits analysis to `/api/analyze` and loads history. |
| `frontend/style.css` | Frontend layout, responsive styling, and component appearance. |
| `fake_news.db` | SQLite storage for analysis history; created/updated by the app. |
| `.env` | Local secrets/settings; keep private and do not commit/share it. |
| `.env.example` | Safe template showing which environment variables can be configured. |
| `.gitignore` | Excludes local secrets, environments, databases, and generated files from Git. |
| `requirements.txt` | Python packages needed to run the backend and integrations. |
| `README.md` | Setup, run, configuration, and test instructions. |
| `tests/test_api.py` | API tests. Its root-page test expects JSON, while the app currently serves HTML at `/`; that expectation may need updating. |
| `test.md` | Existing project audit/test notes; separate from this file-purpose guide. |
| `backend/**/__init__.py`, `model_adapter/__init__.py` | Empty Python package marker files; keep as package structure unless imports are reorganized. |

## Which files are safe to consider optional?

- For the **current browser workflow**, `/api/predict` (`backend/routes/prediction.py`) and `/api/verify` (`backend/routes/verification.py`) are not called directly by `frontend/script.js`. They are still useful standalone API endpoints, so remove them only if nobody needs those APIs or their tests.
- `backend/schemas/response.py` currently appears unused by route declarations. It can be removed only after confirming no external imports or planned response validation depend on it.
- The training CSVs and notebook are not needed to launch the web app while the exported model file exists. Keep them if you want to retrain or audit the model; the CSVs are large, so they can be stored separately if retraining is out of scope.
- Empty `__init__.py` files and `.vscode/settings.json` do not implement app features, but are small package/editor support files rather than duplicate application logic.

Do not delete project files just because they are not called by the visible UI: API clients, tests, retraining, or package imports may rely on them.
