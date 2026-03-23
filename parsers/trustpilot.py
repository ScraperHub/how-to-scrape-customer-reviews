"""Trustpilot review parser. Extracts rating, text, date, verified, helpful votes."""

import re
from bs4 import BeautifulSoup

from models import Review
from parsers.base import ReviewParser


class TrustpilotParser(ReviewParser):
    """
    Parse Trustpilot review cards from HTML.

    Trustpilot structure: review cards in article/section containers.
    Selectors may change; adapt for your target page structure.
    """

    def parse(self, html: str, source_url: str = "") -> list[Review]:
        reviews: list[Review] = []
        soup = BeautifulSoup(html, "html.parser")

        # Trustpilot: review cards use .review-card, [class*="reviewCard"], etc.
        cards = soup.select(
            "article[data-review-id], "
            "[data-review-id], "
            ".review-card, "
            "[class*='reviewCard'], "
            "[class*='review-card'], "
            "section[data-review-id]"
        )
        if not cards:
            cards = soup.select('[class*="review"]')

        for card in cards:
            try:
                review = self._extract_review(card, source_url)
                if review and review.get("text"):
                    reviews.append(review)
            except Exception:
                continue

        return reviews

    def _extract_review(self, card, source_url: str) -> Review:
        review: Review = {"source": "trustpilot", "url": source_url}

        # Rating: e.g. span with data-rating or class containing "star"
        rating_el = card.select_one(
            "[data-rating], "
            "[data-review-rating], "
            ".star-rating, "
            '[class*="star"][class*="rating"]'
        )
        if rating_el:
            rating_str = (
                rating_el.get("data-rating")
                or rating_el.get("data-review-rating")
                or rating_el.get_text(strip=True)
            )
            if rating_str:
                match = re.search(r"(\d+(?:\.\d+)?)", str(rating_str))
                if match:
                    review["rating"] = float(match.group(1))

        # Text: review body (Trustpilot uses reviewContent, review-content__body)
        text_el = card.select_one(
            "[data-review-body], "
            ".review-content__body, "
            ".review-body, "
            "p.review-content, "
            "[class*='reviewContent'], "
            "[class*='review-content']"
        )
        if text_el:
            review["text"] = text_el.get_text(separator=" ", strip=True)

        # Date
        date_el = card.select_one(
            "[data-review-created-at], "
            "time[datetime], "
            ".review-date"
        )
        if date_el:
            review["date"] = (
                date_el.get("datetime")
                or date_el.get("data-review-created-at")
                or date_el.get_text(strip=True)
            )

        # Verified
        verified_el = card.select_one(
            '[class*="verified"], '
            '[data-consumer-name]'
        )
        review["verified"] = verified_el is not None

        # Helpful votes
        helpful_el = card.select_one(
            "[data-review-helpful-count], "
            '[class*="helpful"]'
        )
        if helpful_el:
            txt = helpful_el.get_text(strip=True) or helpful_el.get("data-review-helpful-count", "")
            match = re.search(r"(\d+)", str(txt))
            if match:
                review["helpful_votes"] = int(match.group(1))

        return review
