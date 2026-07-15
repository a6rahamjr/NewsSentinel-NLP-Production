"""CLI for evaluating a saved NewsSentinel model."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sentinlp.data.loader import build_splits, ensure_dataset, load_dataset
from sentinlp.evaluation.metrics import compute_classification_metrics
from sentinlp.models.artifacts import model_path
from sentinlp.models.classifier import NewsClassifier
from sentinlp.utils.config import load_config


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the saved classifier")
    parser.add_argument("--config", default=None)
    args = parser.parse_args()

    config = load_config(args.config)
    dataset_path = ensure_dataset(config)
    frame = load_dataset(dataset_path)
    splits = build_splits(frame, config)
    classifier = NewsClassifier.load(model_path(config))
    predictions = classifier.predict_labels(splits.test.texts)
    metrics = compute_classification_metrics(
        splits.test.labels,
        predictions,
        splits.label_names,
    ).to_dict()
    print(json.dumps(metrics, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
