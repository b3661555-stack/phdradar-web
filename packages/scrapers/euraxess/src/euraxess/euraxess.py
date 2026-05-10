from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any
from urllib.parse import urljoin

import httpx
from selectolax.parser import HTMLParser

from .base import BaseScraper
from .logging_setup import get_logger
from .models import NormalisedPosition
from .normalise import make_normalised, parse_iso_date, parse_iso_datetime

log = get_logger(__name__)


class EuraxessScraper(BaseScraper):
    """Scraper Euraxess.

    Strategie:
      1. Tenter l'API JSON publique (/api/v1/jobs ou variantes). Si elle existe et reste accessible,
         elle est plus rapide et plus stable que le HTML.
      2. Fallback HTML: parser /jobs/search?keywords=phd avec selectolax.

    Au Sprint 1 on implemente directement le fallback HTML, le plus stable a date.
    """

    source = "euraxess"

    async def stream(self, *, limit: int) -> AsyncIterator[NormalisedPosition]:
        async with self._client() as client:
            count = 0
            for page in range(0, self.settings.max_pages):
                url = self._build_search_url(page=page)
                log.info("euraxess_fetch_page", page=page, url=url)
                try:
                    response = await self._fetch_with_retry(client, url)
                except httpx.HTTPError as exc:
                    log.warning("euraxess_page_failed", page=page, error=str(exc))
                    break

                listings = list(self._parse_listing_page(response.text))
                if not listings:
                    log.info("euraxess_no_more_listings", page=page)
                    break

                for stub in listings:
                    if count >= limit:
                        return
                    detail_url = stub["url"]
                    try:
                        detail_response = await self._fetch_with_retry(client, detail_url)
                    except httpx.HTTPError as exc:
                        log.warning("euraxess_detail_failed", url=detail_url, error=str(exc))
                        continue
                    position = self._parse_detail(detail_response.text, stub)
                    if position is None:
                        continue
                    yield position
                    count += 1

    # ------------------------------------------------------------------
    # URL builder
    # ------------------------------------------------------------------
    def _build_search_url(self, page: int) -> str:
        base = self.settings.base_url
        # Endpoint stable a date: /jobs/search?keywords=phd&page=N
        return f"{base}/jobs/search?keywords=phd&page={page}"

    # ------------------------------------------------------------------
    # HTML listing parsing
    # ------------------------------------------------------------------
    def _parse_listing_page(self, html: str) -> list[dict[str, Any]]:
        tree = HTMLParser(html)
        anchors = tree.css('a[href*="/jobs/"]')
        seen: set[str] = set()
        results: list[dict[str, Any]] = []
        for a in anchors:
            href = a.attributes.get("href", "") or ""
            if "/jobs/search" in href or not href:
                continue
            absolute = urljoin(self.settings.base_url + "/", href)
            if absolute in seen:
                continue
            seen.add(absolute)
            title = (a.text(strip=True) or "").strip()
            if not title or len(title) < 8:
                continue
            results.append({"url": absolute, "title": title})
        return results

    # ------------------------------------------------------------------
    # HTML detail parsing
    # ------------------------------------------------------------------
    def _parse_detail(self, html: str, stub: dict[str, Any]) -> NormalisedPosition | None:
        tree = HTMLParser(html)

        title = stub.get("title") or ""
        h1 = tree.css_first("h1")
        if h1:
            title = h1.text(strip=True) or title
        if not title:
            return None

        description = self._extract_text(tree, "div.field--name-body, .node__content, article")
        country = self._extract_dl(tree, ["country", "pays"])
        institution = self._extract_dl(
            tree, ["organisation", "institution", "employer", "employeur"]
        )
        deadline_raw = self._extract_dl(tree, ["application deadline", "deadline", "date limite"])
        posted_raw = self._extract_dl(tree, ["posting date", "date de publication", "publication"])
        stipend_raw = self._extract_dl(
            tree,
            ["offer salary", "salary", "remuneration", "remuneration (gross)", "stipend"],
        )
        language = self._guess_language(title, description)
        disciplines = self._extract_disciplines(tree)

        # source_id stable: derniere section non vide du path de l'URL.
        url = stub["url"]
        source_id = url.rstrip("/").rsplit("/", 1)[-1] or url

        return make_normalised(
            source_id=source_id,
            title=title,
            url=url,
            description=(description or "").strip() or None,
            country=country,
            institution=institution,
            disciplines=disciplines,
            stipend_raw=stipend_raw,
            language=language,
            deadline=parse_iso_date(deadline_raw),
            posted_at=parse_iso_datetime(posted_raw),
            raw={"listing_title": stub.get("title")},
            settings=self.settings,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _extract_text(tree: HTMLParser, selector: str) -> str | None:
        node = tree.css_first(selector)
        if not node:
            return None
        return node.text(strip=True)

    @staticmethod
    def _extract_dl(tree: HTMLParser, labels: list[str]) -> str | None:
        wanted = {label.lower() for label in labels}
        for row in tree.css("dl, div.field, tr"):
            label_node = row.css_first("dt, .field__label, th, strong")
            value_node = row.css_first("dd, .field__item, td, span.value")
            if not label_node or not value_node:
                continue
            label = (label_node.text(strip=True) or "").lower().rstrip(":")
            if any(w in label for w in wanted):
                value = value_node.text(strip=True)
                if value:
                    return value
        return None

    @staticmethod
    def _extract_disciplines(tree: HTMLParser) -> list[str]:
        nodes = tree.css(
            'div.field--name-field-research-field a, '
            '.research-fields a, '
            'a[href*="research_field"]'
        )
        results: list[str] = []
        for n in nodes:
            text = (n.text(strip=True) or "").strip()
            if text and text not in results:
                results.append(text)
        return results

    @staticmethod
    def _guess_language(title: str, description: str | None) -> str | None:
        text = f"{title} {description or ''}".lower()
        if not text.strip():
            return None
        # heuristique tres legere; suffisant au Sprint 1.
        markers = {
            "fr": (" et ", " le ", " la ", "doctorant", "these"),
            "de": (" und ", " der ", " die ", "doktor", "promotion"),
            "es": (" y ", " el ", "doctorado"),
            "it": (" e ", " il ", "dottorato"),
        }
        for code, words in markers.items():
            if any(w in text for w in words):
                return code
        return "en"
