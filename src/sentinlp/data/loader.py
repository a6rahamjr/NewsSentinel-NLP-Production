"""Dataset loading and split construction."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from sentinlp.data.generate_synthetic import GenerationConfig, generate_news_corpus, write_news_corpus
from sentinlp.data.schema import DatasetBundle, DatasetSplit
from sentinlp.utils.config import AppConfig, resolve_path
from sentinlp.utils.logging import get_logger

logger = get_logger("data")

REQUIRED_COLUMNS = {"id", "title", "text", "label", "language", "entities"}


def ensure_dataset(config: AppConfig, samples_per_class: int | None = None) -> Path:
    """Create the synthetic dataset when no local dataset is present."""
    dataset_path = resolve_path(config, config.paths.dataset_path)
    if dataset_path.exists():
        return dataset_path

    count = samples_per_class or config.dataset.samples_per_class
    logger.info("Generating synthetic news corpus at %s", dataset_path)
    frame = generate_news_corpus(
        GenerationConfig(
            labels=config.dataset.labels,
            languages=config.dataset.languages,
            samples_per_class=count,
            seed=config.project.seed,
        )
    )
    return write_news_corpus(frame, dataset_path)


def load_dataset(path: str | Path) -> pd.DataFrame:
    """Load and validate a news corpus CSV."""
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")
    frame = frame.dropna(subset=["text", "label", "language"]).reset_index(drop=True)
    return frame


def build_splits(frame: pd.DataFrame, config: AppConfig) -> DatasetBundle:
    """Build stratified train, validation, and test splits."""
    from sklearn.model_selection import train_test_split

    stratify_key = _stratify_key(
        frame,
        target_rows=max(1, int(round(len(frame) * config.dataset.test_size))),
    )
    train_val, test = train_test_split(
        frame,
        test_size=config.dataset.test_size,
        random_state=config.project.seed,
        stratify=stratify_key,
    )

    val_fraction = config.dataset.validation_size / max(1.0 - config.dataset.test_size, 1e-9)
    target_val_rows = max(1, int(round(len(train_val) * val_fraction)))
    train_key = _stratify_key(train_val, target_rows=target_val_rows)
    train, validation = train_test_split(
        train_val,
        test_size=val_fraction,
        random_state=config.project.seed,
        stratify=train_key,
    )

    def to_split(part: pd.DataFrame) -> DatasetSplit:
        return DatasetSplit(
            texts=part["text"].astype(str).tolist(),
            labels=part["label"].astype(str).tolist(),
            languages=part["language"].astype(str).tolist(),
        )

    return DatasetBundle(
        train=to_split(train),
        validation=to_split(validation),
        test=to_split(test),
        label_names=list(config.dataset.labels),
    )


def _stratify_key(frame: pd.DataFrame, target_rows: int) -> pd.Series | None:
    """Prefer label-language stratification, falling back for tiny splits."""
    rich_key = frame["label"].astype(str) + "::" + frame["language"].astype(str)
    counts = rich_key.value_counts()
    if target_rows >= counts.size and counts.min() >= 2:
        return rich_key

    label_key = frame["label"].astype(str)
    label_counts = label_key.value_counts()
    if target_rows >= label_counts.size and label_counts.min() >= 2:
        return label_key

    return None
