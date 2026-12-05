from datetime import datetime
from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from backend.database.db import Base

class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    headline = Column(String(500), nullable=True)
    article_text = Column(Text, nullable=False)
    news_url = Column(String(2048), nullable=True)
    prediction = Column(String(20), nullable=False)
    confidence = Column(Float, nullable=True)
    groq_explanation = Column(Text, nullable=True)
    suspicious_claims = Column(Text, nullable=True)
    missing_evidence = Column(Text, nullable=True)
    misleading_language = Column(Text, nullable=True)
    ai_assessment = Column(String(30), nullable=False, default="Unverified")
    verification_status = Column(String(100), nullable=False, default="Insufficient evidence")
    verification_sources = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
