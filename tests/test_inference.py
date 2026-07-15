from pathlib import Path

from sentinlp.inference.pipeline import NewsIntelligencePipeline
from sentinlp.training.train import run_training
from sentinlp.utils.config import load_config


def _trained_pipeline(tmp_path: Path) -> NewsIntelligencePipeline:
    config = load_config()
    config.paths.dataset_path = str(tmp_path / "news.csv")
    config.paths.model_dir = str(tmp_path / "models")
    config.paths.report_dir = str(tmp_path / "reports")
    config.dataset.samples_per_class = 10
    config.training.enable_tuning = False
    run_training(config=config, samples_per_class=10, enable_tuning=False)
    return NewsIntelligencePipeline.from_config(config)


def test_inference_returns_structured_result(tmp_path: Path) -> None:
    pipeline = _trained_pipeline(tmp_path)
    result = pipeline.predict(
        "Novanta Systems launched an analytics platform in Berlin with faster chips and cloud security.",
        include_summary=True,
    )
    assert result.label in {"technology", "uncertain"}
    assert result.confidence >= 0
    assert result.language == "en"
    assert result.summary


def test_entity_extraction_offsets_are_valid(tmp_path: Path) -> None:
    pipeline = _trained_pipeline(tmp_path)
    text = "Anna Keller met GreenGrid Energy in Berlin to discuss policy."
    result = pipeline.predict(text, include_summary=False)
    assert result.entities
    for entity in result.entities:
        assert text[entity["start"] : entity["end"]] == entity["text"]
