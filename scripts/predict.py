"""CLI for running inference."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sentinlp.inference.pipeline import NewsIntelligencePipeline
from sentinlp.utils.config import load_config


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict a news article category")
    parser.add_argument("text", help="Article text to classify")
    parser.add_argument("--no-summary", action="store_true")
    args = parser.parse_args()

    pipeline = NewsIntelligencePipeline.from_config(load_config(), bootstrap_if_missing=True)
    result = pipeline.predict(args.text, include_summary=not args.no_summary)
    print(json.dumps(result.__dict__, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
