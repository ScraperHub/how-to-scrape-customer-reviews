"""Review parsers per platform. Register new parsers here."""

from parsers.base import ReviewParser
from parsers.trustpilot import TrustpilotParser

PARSERS: dict[str, type[ReviewParser]] = {
    "trustpilot": TrustpilotParser,
}


def get_parser(platform: str) -> ReviewParser:
    """Return parser instance for platform. Raises KeyError if unknown."""
    cls = PARSERS.get(platform.lower())
    if cls is None:
        raise KeyError(f"Unknown parser: {platform}. Available: {list(PARSERS.keys())}")
    return cls()
