"""
Article fetcher for Chidinma AI Assistant.
Fetches and cleans article text from URLs.
"""

import re
from typing import Tuple
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


class ArticleFetcher:
    """Fetches and extracts readable text from web article URLs."""

    TIMEOUT_SECONDS = 15
    MAX_CONTENT_LENGTH = 50_000  # characters

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    def validate_url(self, url: str) -> Tuple[bool, str]:
        """Return (is_valid, error_message). Empty error means valid."""
        url = url.strip()
        if not url:
            return False, "Please enter a URL."
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https"):
                return False, "URL must start with http:// or https://"
            if not parsed.netloc:
                return False, "URL appears to be missing a domain. Please check and try again."
            return True, ""
        except Exception:
            return False, "That doesn't look like a valid URL. Please double-check it."

    def fetch(self, url: str) -> Tuple[bool, str]:
        """
        Fetch article text from URL.
        Returns (success, content_or_error_message).
        """
        url = url.strip()
        try:
            response = requests.get(url, headers=self.HEADERS, timeout=self.TIMEOUT_SECONDS)
            response.raise_for_status()
        except requests.exceptions.ConnectionError:
            return False, (
                "I couldn't connect to that URL. Please check your internet connection "
                "or verify the link is accessible."
            )
        except requests.exceptions.Timeout:
            return False, (
                "The request timed out. The website might be slow or blocking automated requests. "
                "Try again or paste the article text directly."
            )
        except requests.exceptions.HTTPError as e:
            code = e.response.status_code if e.response is not None else "unknown"
            if code == 403:
                return False, (
                    "Access was denied (403). This site blocks automated reading. "
                    "Try copying and pasting the article text instead."
                )
            if code == 404:
                return False, "That page wasn't found (404). Please check the URL."
            return False, f"The server returned an error ({code}). Please try a different article."
        except requests.exceptions.RequestException as e:
            return False, f"Something went wrong while fetching the article: {str(e)}"

        try:
            text = self._extract_text(response.text)
        except Exception:
            return False, (
                "I had trouble reading the content from that page. "
                "Try pasting the article text directly."
            )

        if not text or len(text.strip()) < 100:
            return False, (
                "I couldn't extract enough readable text from that page. "
                "It might be behind a paywall or use JavaScript rendering. "
                "Try copying and pasting the article text instead."
            )

        return True, text[: self.MAX_CONTENT_LENGTH]

    def _extract_text(self, html: str) -> str:
        """Extract clean text from HTML."""
        soup = BeautifulSoup(html, "html.parser")

        # Remove non-content tags
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
            tag.decompose()

        # Try to find main article content
        article = (
            soup.find("article")
            or soup.find("main")
            or soup.find(class_=re.compile(r"article|content|post|story", re.I))
            or soup.find("body")
        )

        if article:
            text = article.get_text(separator="\n")
        else:
            text = soup.get_text(separator="\n")

        # Clean up whitespace
        lines = [line.strip() for line in text.splitlines()]
        cleaned = "\n".join(line for line in lines if line)
        return cleaned
