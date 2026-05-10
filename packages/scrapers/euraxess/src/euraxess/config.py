from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    supabase_url: str
    supabase_service_key: str
    eur_to_chf: float
    gbp_to_chf: float
    usd_to_chf: float
    base_url: str
    max_pages: int
    page_size: int
    http_timeout_seconds: float
    user_agent: str
    log_level: str

    @classmethod
    def from_env(cls) -> Settings:
        url = os.getenv("SUPABASE_URL", "").strip()
        key = os.getenv("SUPABASE_SERVICE_KEY", "").strip()
        if not url or not key:
            raise RuntimeError(
                "SUPABASE_URL and SUPABASE_SERVICE_KEY must be set (see .env.example)."
            )
        return cls(
            supabase_url=url,
            supabase_service_key=key,
            eur_to_chf=float(os.getenv("EUR_TO_CHF", "0.95")),
            gbp_to_chf=float(os.getenv("GBP_TO_CHF", "1.10")),
            usd_to_chf=float(os.getenv("USD_TO_CHF", "0.88")),
            base_url=os.getenv("EURAXESS_BASE_URL", "https://euraxess.ec.europa.eu").rstrip("/"),
            max_pages=int(os.getenv("EURAXESS_MAX_PAGES", "20")),
            page_size=int(os.getenv("EURAXESS_PAGE_SIZE", "20")),
            http_timeout_seconds=float(os.getenv("HTTP_TIMEOUT_SECONDS", "30")),
            user_agent=os.getenv(
                "HTTP_USER_AGENT",
                "PhDRadarBot/0.1 (+https://phdradar.pages.dev)",
            ),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
