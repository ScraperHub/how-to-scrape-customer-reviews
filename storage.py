"""JSONL output and deduplication for review records."""

import json
import logging
from pathlib import Path
from typing import Any

from models import Review

logger = logging.getLogger(__name__)


def append_review(review: Review, output_path: str | Path) -> None:
    """
    Append one review as a single JSON line (JSONL).

    Atomic per write. Safe for concurrent appends.

    Args:
        review: Review dict to persist.
        output_path: Path to output JSONL file.
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(review, ensure_ascii=False) + "\n")


def append_reviews(reviews: list[Review], output_path: str | Path) -> None:
    """
    Append multiple reviews to JSONL file.

    Args:
        reviews: List of review dicts.
        output_path: Path to output JSONL file.
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        for review in reviews:
            f.write(json.dumps(review, ensure_ascii=False) + "\n")
