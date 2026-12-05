from pydantic import BaseModel, Field, HttpUrl
from typing import Optional

class TextAnalysisRequest(BaseModel):
    headline: Optional[str] = Field(default=None, max_length=500)
    text: Optional[str] = Field(default=None, max_length=100000)
    url: Optional[str] = Field(default=None, max_length=2048)

class VerifyRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=100000)
