"""Typed configuration loading."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


def find_project_root(start: Path | None = None) -> Path:
    """Find the repository root by walking up to the configs directory."""
    current = (start or Path(__file__).resolve()).resolve()
    if current.is_file():
        current = current.parent

    while current != current.parent:
        if (current / "configs").is_dir() and (current / "pyproject.toml").exists():
            return current
        current = current.parent
    return Path.cwd()


PROJECT_ROOT = find_project_root()


@dataclass
class ProjectConfig:
    name: str = "NewsSentinel NLP"
    version: str = "1.0.0"
    seed: int = 42


@dataclass
class PathConfig:
    dataset_path: str = "data/processed/news_corpus.csv"
    model_dir: str = "models/artifacts"
    report_dir: str = "reports"


@dataclass
class DatasetConfig:
    languages: list[str] = field(default_factory=lambda: ["en", "de"])
    labels: list[str] = field(
        default_factory=lambda: ["politics", "economy", "sports", "technology", "health"]
    )
    samples_per_class: int = 120
    test_size: float = 0.2
    validation_size: float = 0.1


@dataclass
class ModelConfig:
    confidence_threshold: float = 0.42
    baseline_max_features: int = 12000
    word_max_features: int = 24000
    char_max_features: int = 16000
    word_ngram_range: tuple[int, int] = (1, 2)
    char_ngram_range: tuple[int, int] = (3, 5)
    logistic_c: float = 4.0
    max_iter: int = 1000


@dataclass
class TrainingConfig:
    enable_tuning: bool = True
    tuning_cv: int = 3
    bootstrap_samples_per_class: int = 40


@dataclass
class ApiConfig:
    host: str = "0.0.0.0"
    port: int = 8000
    max_text_length: int = 12000


@dataclass
class AppConfig:
    project: ProjectConfig = field(default_factory=ProjectConfig)
    paths: PathConfig = field(default_factory=PathConfig)
    dataset: DatasetConfig = field(default_factory=DatasetConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    api: ApiConfig = field(default_factory=ApiConfig)
    root_dir: Path = field(default_factory=lambda: PROJECT_ROOT)


def _coerce_value(current: Any, value: Any) -> Any:
    if isinstance(current, tuple) and isinstance(value, list):
        return tuple(value)
    if isinstance(current, Path) and isinstance(value, str):
        return Path(value)
    return value


def _apply_dict(target: Any, values: dict[str, Any]) -> None:
    for key, value in values.items():
        if not hasattr(target, key):
            continue
        current = getattr(target, key)
        if isinstance(value, dict) and hasattr(current, "__dataclass_fields__"):
            _apply_dict(current, value)
        else:
            setattr(target, key, _coerce_value(current, value))


def resolve_path(config: AppConfig, path_value: str | Path) -> Path:
    """Resolve a configured path relative to the project root."""
    path = Path(path_value)
    if path.is_absolute():
        return path
    return config.root_dir / path


def load_config(config_path: str | Path | None = None) -> AppConfig:
    """Load configuration from YAML with dataclass defaults."""
    root = PROJECT_ROOT
    path = Path(config_path) if config_path else root / "configs" / "default.yaml"
    if not path.is_absolute():
        path = root / path

    config = AppConfig(root_dir=root)
    if path.exists():
        with path.open("r", encoding="utf-8") as handle:
            raw = yaml.safe_load(handle) or {}
        _apply_dict(config, raw)
    return config
