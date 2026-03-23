"""Data models for review extraction."""

from typing import TypedDict


class Review(TypedDict, total=False):
    """Structured review record for sentiment analysis and dashboards."""

    rating: float
    text: str
    date: str
    verified: bool
    helpful_votes: int
    url: str
    source: str
