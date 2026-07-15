"""End-to-end model training routine."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sentinlp.data.loader import build_splits, ensure_dataset, load_dataset
from sentinlp.evaluation.metrics import compute_classification_metrics
from sentinlp.evaluation.reports import save_report
from sentinlp.models.artifacts import (
    build_metadata,
    feature_importance_path,
    metadata_path,
    model_path,
    write_json,
)
from sentinlp.models.classifier import NewsClassifier, build_baseline_pipeline, build_improved_pipeline
from sentinlp.training.tuning import tune_pipeline
from sentinlp.utils.config import AppConfig, load_config, resolve_path
from sentinlp.utils.logging import get_logger
from sentinlp.utils.seed import set_global_seed

logger = get_logger("training")


def run_training(
    config: AppConfig | None = None,
    samples_per_class: int | None = None,
    enable_tuning: bool | None = None,
) -> dict[str, Any]:
    """Generate data if needed, train baseline and improved models, and save artifacts."""
    config = config or load_config()
    set_global_seed(config.project.seed)

    dataset_path = ensure_dataset(config, samples_per_class=samples_per_class)
    frame = load_dataset(dataset_path)
    splits = build_splits(frame, config)
    logger.info("Training on %s samples, validating on %s, testing on %s", len(splits.train), len(splits.validation), len(splits.test))

    baseline = NewsClassifier(
        build_baseline_pipeline(config),
        confidence_threshold=config.model.confidence_threshold,
    ).fit(splits.train.texts, splits.train.labels)
    baseline_pred = baseline.predict_labels(splits.test.texts)
    baseline_metrics = compute_classification_metrics(
        splits.test.labels, baseline_pred, splits.label_names
    ).to_dict()

    improved_pipeline = build_improved_pipeline(config)
    tuning_summary: dict[str, Any] | None = None
    should_tune = config.training.enable_tuning if enable_tuning is None else enable_tuning
    if should_tune:
        logger.info("Running compact hyperparameter tuning")
        improved_pipeline, tuning_summary = tune_pipeline(
            improved_pipeline,
            splits.train.texts + splits.validation.texts,
            splits.train.labels + splits.validation.labels,
            config,
        )
    else:
        improved_pipeline.fit(
            splits.train.texts + splits.validation.texts,
            splits.train.labels + splits.validation.labels,
        )

    improved = NewsClassifier(
        improved_pipeline,
        confidence_threshold=config.model.confidence_threshold,
    )
    improved_pred = improved.predict_labels(splits.test.texts)
    improved_metrics = compute_classification_metrics(
        splits.test.labels, improved_pred, splits.label_names
    ).to_dict()

    artifact_path = improved.save(model_path(config))
    features = {
        label: improved.top_features(label, limit=15)
        for label in splits.label_names
    }
    write_json(feature_importance_path(config), features)

    report = {
        "dataset_path": str(Path(dataset_path)),
        "rows": int(len(frame)),
        "splits": {
            "train": len(splits.train),
            "validation": len(splits.validation),
            "test": len(splits.test),
        },
        "baseline_metrics": baseline_metrics,
        "improved_metrics": improved_metrics,
        "tuning": tuning_summary,
        "model_path": str(artifact_path),
        "feature_importance_path": str(feature_importance_path(config)),
    }

    metadata = build_metadata(config, improved_metrics, dataset_rows=len(frame))
    write_json(metadata_path(config), metadata)
    save_report(report, resolve_path(config, config.paths.report_dir) / "training_report.json")
    logger.info("Saved model artifact to %s", artifact_path)
    return report
