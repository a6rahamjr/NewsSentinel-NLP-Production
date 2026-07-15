"""CLI for training NewsSentinel NLP."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sentinlp.training.train import run_training
from sentinlp.utils.config import load_config


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the NewsSentinel NLP classifier")
    parser.add_argument("--config", default=None, help="Path to YAML config")
    parser.add_argument("--samples-per-class", type=int, default=None)
    parser.add_argument("--no-tuning", action="store_true", help="Disable grid search")
    args = parser.parse_args()

    config = load_config(args.config)
    report = run_training(
        config=config,
        samples_per_class=args.samples_per_class,
        enable_tuning=not args.no_tuning,
    )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
