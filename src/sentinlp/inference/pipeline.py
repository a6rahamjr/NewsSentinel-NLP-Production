"""Production inference pipeline."""

from __future__ import annotations

import time
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from sentinlp.data.preprocessing import detect_language, normalize_text
from sentinlp.models.artifacts import metadata_path, model_path, read_json
from sentinlp.models.classifier import NewsClassifier
from sentinlp.models.entity_extractor import GazetteerEntityExtractor
from sentinlp.models.summarizer import ExtractiveSummarizer
from sentinlp.utils.config import AppConfig, load_config


@dataclass(frozen=True)
class InferenceResult:
    """Complete structured inference output."""

    request_id: str
    language: str
    label: str
    confidence: float
    probabilities: dict[str, float]
    entities: list[dict[str, Any]]
    summary: str | None
    model_version: str
    processing_time_ms: float


class NewsIntelligencePipeline:
    """Classifier, entity extractor, and summarizer composition."""

    def __init__(self, classifier: NewsClassifier, metadata: dict[str, Any]) -> None:
        self.classifier = classifier
        self.metadata = metadata
        self.entity_extractor = GazetteerEntityExtractor()
        self.summarizer = ExtractiveSummarizer()

    @classmethod
    def from_config(
        cls,
        config: AppConfig | None = None,
        bootstrap_if_missing: bool = False,
    ) -> "NewsIntelligencePipeline":
        config = config or load_config()
        artifact = model_path(config)
        meta = metadata_path(config)
        if (not artifact.exists() or not meta.exists()) and bootstrap_if_missing:
            from sentinlp.training.train import run_training

            run_training(
                config=config,
                samples_per_class=config.training.bootstrap_samples_per_class,
                enable_tuning=False,
            )
        if not artifact.exists():
            raise FileNotFoundError(f"Model artifact not found: {artifact}")
        metadata = read_json(meta) if meta.exists() else {"version": config.project.version}
        return cls(classifier=NewsClassifier.load(artifact), metadata=metadata)

    def predict(self, text: str, include_summary: bool = True) -> InferenceResult:
        started = time.perf_counter()
        cleaned = normalize_text(text)
        prediction = self.classifier.predict(cleaned)
        entities = [asdict(entity) for entity in self.entity_extractor.extract(cleaned)]
        summary = (
            self.summarizer.summarize(cleaned, label=prediction.label)
            if include_summary
            else None
        )
        elapsed = (time.perf_counter() - started) * 1000
        return InferenceResult(
            request_id=str(uuid.uuid4())[:8],
            language=detect_language(cleaned),
            label=prediction.label,
            confidence=prediction.confidence,
            probabilities=prediction.probabilities,
            entities=entities,
            summary=summary,
            model_version=str(self.metadata.get("version", "unknown")),
            processing_time_ms=round(elapsed, 2),
        )


def load_pipeline_from_artifact(path: str | Path) -> NewsIntelligencePipeline:
    """Load a pipeline directly from a classifier path."""
    classifier = NewsClassifier.load(path)
    return NewsIntelligencePipeline(classifier=classifier, metadata={"version": "custom"})
