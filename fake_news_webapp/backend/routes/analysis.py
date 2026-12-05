import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import Analysis
from backend.schemas.request import TextAnalysisRequest
from backend.services.groq_service import GroqService
from backend.services.factcheck_service import FactCheckService
from backend.services.url_service import extract_article
from model_adapter.model_loader import ModelAdapter
from backend.core.config import MODEL_PATH

router = APIRouter(prefix="/api", tags=["Analysis"])
model = ModelAdapter(MODEL_PATH)
groq = GroqService()
factcheck = FactCheckService()

@router.post("/analyze")
def analyze(payload: TextAnalysisRequest, db: Session = Depends(get_db)):
    headline = (payload.headline or "").strip() or None
    text = (payload.text or "").strip()
    url = (payload.url or "").strip() or None

    if url and not text:
        try:
            extracted = extract_article(url)
            headline = headline or extracted["headline"] or None
            text = extracted["text"]
            url = extracted["url"]
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"URL extraction failed: {exc}")
    if not headline and not text:
        raise HTTPException(status_code=422, detail="Provide article text, a headline, or a public news URL.")

    combined = f"{headline or ''} {text}".strip()
    ml = model.predict(combined)
    groq_result = groq.analyze(combined, ml["prediction"], ml["confidence"])
    verification = factcheck.verify(combined)
    ai_assessment = groq_result["ai_assessment"]
    if verification["sources"] and ai_assessment not in {"Likely Real", "Likely Fake", "Misleading"}:
        ai_assessment = "Likely Real" if ml["prediction"] == "REAL" else "Likely Fake"

    record = Analysis(
        headline=headline,
        article_text=text or combined,
        news_url=url,
        prediction=ml["prediction"],
        confidence=ml["confidence"],
        groq_explanation=groq_result["explanation"],
        suspicious_claims=json.dumps(groq_result["suspicious_claims"]),
        missing_evidence=json.dumps(groq_result["missing_evidence"]),
        misleading_language=json.dumps(groq_result["misleading_language"]),
        ai_assessment=ai_assessment,
        verification_status=verification["status"],
        verification_sources=json.dumps(verification["sources"]),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return _serialize(record)

def _serialize(record: Analysis):
    try:
        suspicious = json.loads(record.suspicious_claims or "[]")
    except json.JSONDecodeError:
        suspicious = []
    try:
        missing = json.loads(record.missing_evidence or "[]")
    except json.JSONDecodeError:
        missing = []
    try:
        misleading = json.loads(record.misleading_language or "[]")
    except json.JSONDecodeError:
        misleading = []
    try:
        sources = json.loads(record.verification_sources or "[]")
    except json.JSONDecodeError:
        sources = []
    return {
        "id": record.id,
        "headline": record.headline,
        "article_text": record.article_text,
        "news_url": record.news_url,
        "prediction": record.prediction,
        "confidence": record.confidence,
        "groq_explanation": record.groq_explanation,
        "suspicious_claims": suspicious,
        "missing_evidence": missing,
        "misleading_language": misleading,
        "ai_assessment": getattr(record, "ai_assessment", "Unverified"),
        "verification_status": record.verification_status,
        "verification_sources": sources,
        "created_at": record.created_at,
    }
