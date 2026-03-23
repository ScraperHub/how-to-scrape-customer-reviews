"""Abstract base for platform-specific review parsers."""

from abc import ABC, abstractmethod

from models import Review


class ReviewParser(ABC):
    """Protocol for extracting structured reviews from HTML."""

    @abstractmethod
    def parse(self, html: str, source_url: str = "") -> list[Review]:
        """
        Extract reviews from page HTML.

        Args:
            html: Raw HTML from Crawlbase.
            source_url: URL of the page (for record attribution).

        Returns:
            List of Review dicts.
        """
        ...
