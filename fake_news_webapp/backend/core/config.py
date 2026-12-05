import os
from pathlib import Path
from dotenv import load_dotenv

APP_ROOT = Path(__file__).resolve().parents[2]
ORIGINAL_PROJECT = APP_ROOT.parent
load_dotenv(APP_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{APP_ROOT / 'fake_news.db'}")
MODEL_PATH = Path(os.getenv("MODEL_PATH", ORIGINAL_PROJECT / "models" / "fake_news_model.pkl"))
FACTCHECK_API_KEY = os.getenv("FACTCHECK_API_KEY", "").strip()
