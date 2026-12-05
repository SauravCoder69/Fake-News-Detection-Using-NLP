from fastapi import APIRouter
from backend.schemas.request import VerifyRequest
from backend.services.factcheck_service import FactCheckService

router = APIRouter(prefix="/api", tags=["Verification"])
service = FactCheckService()

@router.post("/verify")
def verify(payload: VerifyRequest):
    result = service.verify(payload.text)
    return {
        "status": result["status"],
        "sources": result["sources"],
        "note": result.get("note"),
    }
