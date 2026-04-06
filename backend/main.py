from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware

from crew import run_locallens_crew
from errors import LocalLensError
from models import SearchRequest, SearchResponse


app = FastAPI(
    title="LocalLens API",
    description="Vibe-based local discovery with neighborhood context.",
    version="0.1.0",
)

frontend_origin = os.getenv("FRONTEND_ORIGIN", "").strip()
allow_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
if frontend_origin:
    allow_origins.append(frontend_origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/search", response_model=SearchResponse)
def search(request: SearchRequest):
    try:
        return run_locallens_crew(request.query)
    except LocalLensError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
