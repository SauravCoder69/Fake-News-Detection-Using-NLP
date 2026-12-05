from fastapi import APIRouter, HTTPException
from backend.schemas.request import TextAnalysisRequest
from model_adapter.model_loader import ModelAdapter
from backend.core.config import MODEL_PATH

router = APIRouter(prefix="/api", tags=["Prediction"])
adapter = ModelAdapter(MODEL_PATH)

@router.post("/predict")
def predict(payload: TextAnalysisRequest):
    text = (payload.text or "").strip()
    headline = (payload.headline or "").strip()
    combined = f"{headline} {text}".strip()
    if not combined:
        raise HTTPException(status_code=422, detail="Provide headline or article text.")
    try:
        result = adapter.predict(combined)
        return {
            "prediction": result["prediction"],
            "confidence": result["confidence"],
            "raw_label": result["raw_label"],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"ML prediction failed: {type(exc).__name__}: {exc}")
