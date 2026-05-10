from __future__ import annotations

from euraxess.config import Settings
from euraxess.euraxess import EuraxessScraper

SAMPLE_LISTING_HTML = """
<html><body>
  <ul class="search-results">
    <li><a href="/jobs/search?page=2">Next</a></li>
    <li><a href="/jobs/123-phd-in-nlp">PhD in NLP at EPFL</a></li>
    <li><a href="https://euraxess.ec.europa.eu/jobs/456-climate-modelling">PhD in Climate Modelling</a></li>
    <li><a href="">Empty</a></li>
    <li><a href="/about">Generic</a></li>
  </ul>
</body></html>
"""


def _settings() -> Settings:
    return Settings(
        supabase_url="https://x.supabase.co",
        supabase_service_key="k",
        eur_to_chf=1.0,
        gbp_to_chf=1.0,
        usd_to_chf=1.0,
        base_url="https://euraxess.ec.europa.eu",
        max_pages=1,
        page_size=10,
        http_timeout_seconds=5.0,
        user_agent="ua",
        log_level="INFO",
    )


def test_parse_listing_page_extracts_only_job_links() -> None:
    scraper = EuraxessScraper(_settings())
    listings = scraper._parse_listing_page(SAMPLE_LISTING_HTML)
    urls = sorted(item["url"] for item in listings)
    assert urls == [
        "https://euraxess.ec.europa.eu/jobs/123-phd-in-nlp",
        "https://euraxess.ec.europa.eu/jobs/456-climate-modelling",
    ]
