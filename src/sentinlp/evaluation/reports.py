"""Evaluation report writers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def save_report(payload: dict[str, Any], output_path: str | Path) -> Path:
    """Write a JSON report."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
    return path
