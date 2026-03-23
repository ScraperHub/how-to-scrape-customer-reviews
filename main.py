"""
CLI entry point for review scraping.

Usage:
    python main.py <url> [options]
    python main.py https://www.trustpilot.com/review/example.com --platform trustpilot
"""
import argparse
import logging
import sys

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from config import (
    DEFAULT_MAX_PAGES,
    DEFAULT_OUTPUT_PATH,
    DEFAULT_TIMEOUT_SECONDS,
    RETRY_ATTEMPTS,
    RETRY_MAX_WAIT_SECONDS,
    RETRY_MIN_WAIT_SECONDS,
    get_token,
)
from fetcher import fetch_page
from models import Review
from pagination import build_page_urls
from parsers import get_parser
from storage import append_reviews

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def scrape_reviews(
    url: str,
    *,
    platform: str = "trustpilot",
    max_pages: int = DEFAULT_MAX_PAGES,
    output_path: str = DEFAULT_OUTPUT_PATH,
    page_wait: int | None = None,
    scroll: bool = False,
) -> int:
    """
    Scrape reviews from URL, parse, and append to JSONL.

    Returns:
        Total number of reviews written.
    """
    parser = get_parser(platform)
    total = 0

    @retry(
        stop=stop_after_attempt(RETRY_ATTEMPTS),
        wait=wait_exponential(
            min=RETRY_MIN_WAIT_SECONDS,
            max=RETRY_MAX_WAIT_SECONDS,
        ),
        retry=retry_if_exception_type((ConnectionError,)),
        reraise=True,
    )
    def _fetch(u: str) -> str:
        return fetch_page(u, page_wait=page_wait, scroll=scroll, timeout=DEFAULT_TIMEOUT_SECONDS)

    for page_url in build_page_urls(url, max_pages=max_pages):
        try:
            html = _fetch(page_url)
            reviews = parser.parse(html, source_url=page_url)
            for r in reviews:
                r["url"] = page_url
            append_reviews(reviews, output_path)
            total += len(reviews)
            logger.info("Fetched %d reviews from %s", len(reviews), page_url)
            if len(reviews) == 0:
                break
        except Exception as e:
            logger.exception("Failed for %s: %s", page_url, e)
            break

    return total


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scrape customer reviews via Crawlbase Crawling API."
    )
    parser.add_argument("url", help="Base review page URL")
    parser.add_argument(
        "--platform",
        default="trustpilot",
        choices=["trustpilot"],
        help="Parser platform (default: trustpilot)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=DEFAULT_MAX_PAGES,
        help=f"Max pages to scrape (default: {DEFAULT_MAX_PAGES})",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=DEFAULT_OUTPUT_PATH,
        help=f"Output JSONL path (default: {DEFAULT_OUTPUT_PATH})",
    )
    parser.add_argument(
        "--page-wait",
        type=int,
        default=None,
        help="Milliseconds to wait for dynamic content (JS token)",
    )
    parser.add_argument(
        "--scroll",
        action="store_true",
        help="Enable scrolling for infinite-scroll pages",
    )
    args = parser.parse_args()

    get_token()
    total = scrape_reviews(
        args.url,
        platform=args.platform,
        max_pages=args.max_pages,
        output_path=args.output,
        page_wait=args.page_wait,
        scroll=args.scroll,
    )
    logger.info("Total: %d reviews written to %s", total, args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
