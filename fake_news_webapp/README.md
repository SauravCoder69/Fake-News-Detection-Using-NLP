# Fake News Detector

A local web application that predicts whether a news headline or article is likely real or fake. It combines an existing machine-learning model with Groq AI analysis and Google Fact Check Tools evidence.

## Requirements

- Windows
- Python 3.11
- Internet connection for Groq and Google Fact Check Tools

## Easy Setup

Open **PowerShell** and run these commands.

### 1. Open the project

```powershell
cd "D:\Fake News Detection\fake_news_webapp"
```

### 2. Create a virtual environment

```powershell
py -3.11 -m venv .venv
```

### 3. Activate the virtual environment

```powershell
& ".\.venv\Scripts\Activate.ps1"
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
& ".\.venv\Scripts\Activate.ps1"
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Configure API keys

Create or open the `.env` file:

```powershell
Copy-Item .env.example .env
notepad .env
```

Add your real credentials:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
FACTCHECK_API_KEY=your_google_factcheck_api_key
DATABASE_URL=sqlite:///fake_news.db
```

Keep `.env` private. Never share or publish it.

## Run the Application

```powershell
cd "D:\Fake News Detection\fake_news_webapp"
$env:PYTHONPATH="."
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open:

- Website: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Keep the PowerShell window open while using the application.

## Stop the Application

Press `Ctrl+C` in the PowerShell window.

## Run Tests

```powershell
cd "D:\Fake News Detection\fake_news_webapp"
$env:PYTHONPATH="."
python -m pytest -q tests/test_api.py
```

## Main Features

- Analyze a headline and news text
- Analyze a public article URL
- View an ML prediction and confidence score
- View Groq AI analysis
- Identify suspicious claims and missing evidence
- View Google fact-check matches
- Save and retrieve analysis history
- Delete previous analyses
- Use the responsive dashboard on desktop and mobile

## API Keys

### Groq

Set `GROQ_API_KEY` in `.env`. The configured model is:

```env
GROQ_MODEL=openai/gpt-oss-20b
```

### Google Fact Check Tools

Set `FACTCHECK_API_KEY` in `.env`.

If an API key is missing or unavailable:

- The existing ML model will continue working.
- Groq or fact-check analysis will show an unavailable status.
- The application will not invent sources or verification results.

## Troubleshooting

### Port is already in use

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

Then open http://127.0.0.1:8001.

### Module not found

Make sure the virtual environment is active. The prompt should begin with `(.venv)`.

Then reinstall dependencies:

```powershell
pip install -r requirements.txt
```

### API key does not work

- Check that the key is in `.env`.
- Restart the backend after changing `.env`.
- Do not add the key inside JavaScript or HTML files.

## Project Structure

```text
fake_news_webapp/
├── backend/
│   ├── core/
│   ├── database/
│   ├── routes/
│   ├── schemas/
│   └── services/
├── frontend/
├── model_adapter/
├── tests/
├── .env
├── .env.example
├── requirements.txt
├── README.md
└── test.md
```
