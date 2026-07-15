"""Artifact path and metadata helpers."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sentinlp.utils.config import AppConfig, resolve_path

MODEL_FILENAME = "news_classifier.joblib"
METADATA_FILENAME = "metadata.json"
FEATURES_FILENAME = "feature_importance.json"


def model_path(config: AppConfig) -> Path:
    return resolve_path(config, config.paths.model_dir) / MODEL_FILENAME


def metadata_path(config: AppConfig) -> Path:
    return resolve_path(config, config.paths.model_dir) / METADATA_FILENAME


def feature_importance_path(config: AppConfig) -> Path:
    return resolve_path(config, config.paths.model_dir) / FEATURES_FILENAME


def write_json(path: str | Path, payload: dict[str, Any]) -> Path:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
    return output


def read_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def build_metadata(config: AppConfig, metrics: dict[str, Any], dataset_rows: int) -> dict[str, Any]:
    return {
        "project": config.project.name,
        "version": config.project.version,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "seed": config.project.seed,
        "labels": config.dataset.labels,
        "dataset_rows": dataset_rows,
        "model_type": "word+char tfidf logistic regression",
        "metrics": metrics,
    }
