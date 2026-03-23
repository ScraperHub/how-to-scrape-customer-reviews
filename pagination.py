"""URL building and page iteration for paginated review sites."""

from typing import Iterator
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from config import DEFAULT_MAX_PAGES


def build_page_urls(
    base_url: str,
    max_pages: int = DEFAULT_MAX_PAGES,
    page_param: str = "page",
) -> Iterator[str]:
    """
    Yield paginated URLs from a base URL.

    Supports ?page=N and similar query patterns. First URL is base_url as-is.

    Args:
        base_url: Base review page URL (e.g. without page param).
        max_pages: Maximum number of pages to generate.
        page_param: Query parameter name for page number.

    Yields:
        URL strings for each page.
    """
    parsed = urlparse(base_url)
    query = parse_qs(parsed.query, keep_blank_values=True)

    for page_num in range(1, max_pages + 1):
        q = query.copy()
        q[page_param] = [str(page_num)]
        new_query = urlencode(q, doseq=True)
        new_parsed = parsed._replace(query=new_query)
        yield urlunparse(new_parsed)


def add_page_to_url(url: str, page: int, page_param: str = "page") -> str:
    """
    Add or replace page parameter in URL.

    Args:
        url: Original URL.
        page: Page number (1-based).
        page_param: Query parameter name.

    Returns:
        URL with page parameter set.
    """
    parsed = urlparse(url)
    query = parse_qs(parsed.query, keep_blank_values=True)
    query[page_param] = [str(page)]
    new_query = urlencode(query, doseq=True)
    new_parsed = parsed._replace(query=new_query)
    return urlunparse(new_parsed)
