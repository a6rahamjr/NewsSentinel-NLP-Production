from pathlib import Path

from sentinlp.models.artifacts import metadata_path, model_path
from sentinlp.training.train import run_training
from sentinlp.utils.config import load_config


def test_training_pipeline_saves_artifacts(tmp_path: Path) -> None:
    config = load_config()
    config.paths.dataset_path = str(tmp_path / "news.csv")
    config.paths.model_dir = str(tmp_path / "models")
    config.paths.report_dir = str(tmp_path / "reports")
    config.dataset.samples_per_class = 10
    config.dataset.test_size = 0.2
    config.dataset.validation_size = 0.1
    config.training.enable_tuning = False

    report = run_training(config=config, samples_per_class=10, enable_tuning=False)

    assert model_path(config).exists()
    assert metadata_path(config).exists()
    assert report["improved_metrics"]["accuracy"] >= 0.8
    assert report["baseline_metrics"]["accuracy"] >= 0.6
