from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class PredictionResponse(BaseModel):
    prediction: str
    confidence: Optional[float]
    raw_label: int

class SourceResponse(BaseModel):
    name: str
    title: str
    url: str
    claim_text: Optional[str] = None
    claimant: Optional[str] = None
    publisher: Optional[str] = None
    rating: Optional[str] = None
    review_date: Optional[str] = None
    source_url: Optional[str] = None

class AnalysisResponse(BaseModel):
    id: Optional[int] = None
    headline: Optional[str] = None
    article_text: str
    news_url: Optional[str] = None
    prediction: str
    confidence: Optional[float]
    groq_explanation: str
    suspicious_claims: list[str]
    missing_evidence: list[str]
    misleading_language: list[str]
    ai_assessment: str
    verification_status: str
    verification_sources: list[SourceResponse]
    created_at: Optional[datetime] = None
