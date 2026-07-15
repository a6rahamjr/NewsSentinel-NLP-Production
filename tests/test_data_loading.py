from pathlib import Path

from sentinlp.data.generate_synthetic import GenerationConfig, generate_news_corpus, write_news_corpus
from sentinlp.data.loader import load_dataset


def test_synthetic_dataset_is_reproducible(tmp_path: Path) -> None:
    config = GenerationConfig(
        labels=["politics", "economy"],
        languages=["en", "de"],
        samples_per_class=4,
        seed=7,
    )
    first = generate_news_corpus(config)
    second = generate_news_corpus(config)
    assert first.equals(second)
    assert set(first["label"]) == {"politics", "economy"}
    assert set(first["language"]) == {"en", "de"}


def test_dataset_loader_validates_columns(tmp_path: Path) -> None:
    frame = generate_news_corpus(
        GenerationConfig(
            labels=["technology"],
            languages=["en"],
            samples_per_class=3,
            seed=3,
        )
    )
    path = write_news_corpus(frame, tmp_path / "news.csv")
    loaded = load_dataset(path)
    assert len(loaded) == 3
    assert {"text", "label", "language", "entities"}.issubset(loaded.columns)
