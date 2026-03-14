"""
modules/scraper.py
Brand website scraper — extracts text, marketing copy, slogans, and visual hints.
"""

import re
import time
import logging
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class BrandScraper:
    """
    Scrapes a brand website to extract brand information.
    Follows internal links up to a configurable depth to maximize content extraction.
    """

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/121.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    # HTML tags that carry meaningful content
    CONTENT_TAGS = [
        "h1", "h2", "h3", "h4", "h5",
        "p", "li", "blockquote", "figcaption",
        "span", "div", "section", "article",
        "strong", "em", "label", "a",
    ]

    # URL path keywords that signal brand-relevant pages
    PRIORITY_PATHS = [
        "about", "story", "brand", "mission", "values",
        "philosophy", "sustainability", "product", "ingredients",
        "collection", "manifesto", "ethos", "vision",
    ]

    # Tags/attributes to strip (noise)
    STRIP_TAGS = [
        "script", "style", "noscript", "iframe", "nav",
        "footer", "header", "button", "form", "input",
        "svg", "path", "meta", "link",
    ]

    def __init__(self, config: Optional[dict] = None):
        cfg = config or {}
        self.max_pages = cfg.get("max_pages", 15)
        self.max_depth = cfg.get("max_depth", 2)
        self.request_delay = cfg.get("request_delay", 0.8)
        self.timeout = cfg.get("timeout", 15)
        self.session = requests.Session()
        self.session.headers.update(self.DEFAULT_HEADERS)

    # ── Public ─────────────────────────────────────────────────────────────────

    def scrape(self, url: str) -> str:
        """
        Scrape the given URL and up to max_pages linked pages.
        Returns a consolidated, cleaned text block.
        """
        base_domain = self._get_domain(url)
        visited: set[str] = set()
        queue: list[tuple[str, int]] = [(url, 0)]
        all_sections: list[str] = []

        logger.info(f"Starting scrape of {url} (max_pages={self.max_pages})")

        while queue and len(visited) < self.max_pages:
            current_url, depth = queue.pop(0)
            if current_url in visited:
                continue

            try:
                html = self._fetch(current_url)
                visited.add(current_url)
                soup = BeautifulSoup(html, "html.parser")

                section = self._extract_text(soup, current_url)
                if section.strip():
                    all_sections.append(f"=== PAGE: {current_url} ===\n{section}")
                    logger.info(f"  ✓ Scraped: {current_url} ({len(section)} chars)")

                # Discover new links
                if depth < self.max_depth:
                    new_links = self._discover_links(
                        soup, current_url, base_domain, visited
                    )
                    for link in new_links:
                        if link not in visited:
                            queue.append((link, depth + 1))

                time.sleep(self.request_delay)

            except Exception as e:
                logger.warning(f"  ✗ Failed to scrape {current_url}: {e}")

        logger.info(f"Scraping complete. Pages visited: {len(visited)}")
        return "\n\n".join(all_sections)

    def save(self, text: str, path: Path) -> None:
        """Save scraped text to file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        logger.info(f"Saved {len(text):,} chars to {path}")

    # ── Private ────────────────────────────────────────────────────────────────

    def _fetch(self, url: str) -> str:
        resp = self.session.get(url, timeout=self.timeout, allow_redirects=True)
        resp.raise_for_status()
        return resp.text

    def _extract_text(self, soup: BeautifulSoup, page_url: str) -> str:
        """Extract meaningful text from a parsed page."""
        # Remove noise tags
        for tag in soup.find_all(self.STRIP_TAGS):
            tag.decompose()

        lines: list[str] = []

        # Meta description — often contains the brand pitch
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc and meta_desc.get("content"):
            lines.append(f"[META DESCRIPTION] {meta_desc['content']}")

        # Page title
        title = soup.find("title")
        if title and title.text.strip():
            lines.append(f"[TITLE] {title.text.strip()}")

        # OG tags (often carry marketing copy)
        for og_tag in ["og:title", "og:description", "og:site_name"]:
            tag = soup.find("meta", property=og_tag)
            if tag and tag.get("content"):
                lines.append(f"[OG:{og_tag}] {tag['content']}")

        # Main body content
        for tag in soup.find_all(self.CONTENT_TAGS):
            text = tag.get_text(separator=" ", strip=True)
            text = self._clean_text(text)
            if text and len(text) > 20:
                lines.append(text)

        # Deduplicate while preserving order
        seen: set[str] = set()
        unique_lines: list[str] = []
        for line in lines:
            key = line[:80].lower()
            if key not in seen:
                seen.add(key)
                unique_lines.append(line)

        return "\n".join(unique_lines)

    def _discover_links(
        self,
        soup: BeautifulSoup,
        base_url: str,
        base_domain: str,
        visited: set,
    ) -> list[str]:
        """Find internal links, prioritising brand-relevant pages."""
        links: list[str] = []
        priority_links: list[str] = []

        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"].strip()
            full_url = urljoin(base_url, href)
            full_url = full_url.split("#")[0].split("?")[0]  # clean

            if not full_url.startswith("http"):
                continue
            if self._get_domain(full_url) != base_domain:
                continue
            if full_url in visited:
                continue

            path = urlparse(full_url).path.lower()
            if any(kw in path for kw in self.PRIORITY_PATHS):
                priority_links.append(full_url)
            else:
                links.append(full_url)

        # Return priority links first
        return priority_links + links

    @staticmethod
    def _get_domain(url: str) -> str:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        return domain.removeprefix("www.")

    @staticmethod
    def _clean_text(text: str) -> str:
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"[^\x20-\x7E\u00C0-\u024F\u2018-\u2019\u201C\u201D]", "", text)
        return text.strip()
