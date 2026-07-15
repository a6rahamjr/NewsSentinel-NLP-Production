"""Shared data structures."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DatasetSplit:
    """Container for a labeled text split."""

    texts: list[str]
    labels: list[str]
    languages: list[str]

    def __len__(self) -> int:
        return len(self.texts)


@dataclass(frozen=True)
class DatasetBundle:
    """Train, validation, and test splits."""

    train: DatasetSplit
    validation: DatasetSplit
    test: DatasetSplit
    label_names: list[str]
