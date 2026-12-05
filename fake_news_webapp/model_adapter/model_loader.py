import re
import threading
from pathlib import Path

import joblib
from nltk.corpus import stopwords

URL_RE = re.compile(r"http\S+|www\.\S+")
HTML_RE = re.compile(r"<.*?>")
MAIL_RE = re.compile(r"\S+@\S+")
NON_ALPHA_RE = re.compile(r"[^a-z\s]")
SPACE_RE = re.compile(r"\s+")

_stopwords = None
_model = None
_lock = threading.Lock()

def _load_stopwords():
    global _stopwords
    if _stopwords is None:
        try:
            _stopwords = set(stopwords.words("english"))
        except LookupError:
            import nltk
            nltk.download("stopwords", quiet=True)
            _stopwords = set(stopwords.words("english"))
    return _stopwords

def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = URL_RE.sub(" ", text)
    text = HTML_RE.sub(" ", text)
    text = MAIL_RE.sub(" ", text)
    text = NON_ALPHA_RE.sub(" ", text)
    text = SPACE_RE.sub(" ", text)
    return text.strip()

def preprocess_for_model(text: str) -> str:
    cleaned = clean_text(text)
    forbidden = _load_stopwords()
    return " ".join(word for word in cleaned.split() if word not in forbidden and len(word) > 2)

class ModelAdapter:
    def __init__(self, model_path: Path):
        self.model_path = model_path

    def load(self):
        global _model
        with _lock:
            if _model is None:
                if not self.model_path.exists():
                    raise FileNotFoundError(f"Existing model not found: {self.model_path}")
                _model = joblib.load(self.model_path)
        return _model

    def predict(self, text: str):
        model = self.load()
        processed = preprocess_for_model(text)
        prediction_input = [processed] if processed else [""]
        raw_label = int(model.predict(prediction_input)[0])
        label = "REAL" if raw_label == 1 else "FAKE"

        confidence = None
        if hasattr(model, "predict_proba"):
            confidence = float(max(model.predict_proba(prediction_input)[0]))
        elif hasattr(model, "decision_function"):
            import numpy as np
            decision = float(model.decision_function(prediction_input)[0])
            confidence = float(1 / (1 + np.exp(-abs(decision))))

        return {
            "prediction": label,
            "confidence": round(confidence, 4) if confidence is not None else None,
            "raw_label": raw_label,
            "model_status": "loaded",
        }
