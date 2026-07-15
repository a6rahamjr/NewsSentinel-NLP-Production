"""FastAPI service for NewsSentinel NLP."""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from sentinlp.inference.pipeline import NewsIntelligencePipeline
from sentinlp.utils.config import load_config

config = load_config()

app = FastAPI(
    title="NewsSentinel NLP API",
    description="Multilingual news classification, entity extraction, and extractive summaries.",
    version=config.project.version,
)


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=config.api.max_text_length)
    include_summary: bool = True


class PredictResponse(BaseModel):
    request_id: str
    language: str
    label: str
    confidence: float
    probabilities: dict[str, float]
    entities: list[dict]
    summary: str | None
    model_version: str
    processing_time_ms: float


@lru_cache(maxsize=1)
def get_pipeline() -> NewsIntelligencePipeline:
    return NewsIntelligencePipeline.from_config(config, bootstrap_if_missing=True)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "service": config.project.name, "version": config.project.version}


@app.get("/metadata")
def metadata() -> dict:
    return get_pipeline().metadata


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest) -> PredictResponse:
    try:
        result = get_pipeline().predict(request.text, include_summary=request.include_summary)
        return PredictResponse(**result.__dict__)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
