from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from backend.database.db import Base, engine, ensure_sqlite_columns
from backend.database import models
from backend.routes.prediction import router as prediction_router
from backend.routes.analysis import router as analysis_router
from backend.routes.verification import router as verification_router
from backend.routes.history import router as history_router

Base.metadata.create_all(bind=engine)
ensure_sqlite_columns()

app = FastAPI(
    title="AI-Powered Fake News Detection & Fact Verification",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(prediction_router)
app.include_router(analysis_router)
app.include_router(verification_router)
app.include_router(history_router)



@app.get("/health")
def health():
    return {"status": "healthy", "database": "connected"}

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
