from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

import httpx
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from .config import Settings
from .logging_setup import get_logger
from .models import NormalisedPosition
from .supabase_sink import SupabaseSink

log = get_logger(__name__)


class BaseScraper(ABC):
    source: str = "base"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            timeout=self.settings.http_timeout_seconds,
            headers={
                "User-Agent": self.settings.user_agent,
                "Accept": "application/json,text/html;q=0.9,*/*;q=0.5",
                "Accept-Language": "en,fr;q=0.8",
            },
            http2=True,
            follow_redirects=True,
        )

    async def _fetch_with_retry(
        self, client: httpx.AsyncClient, url: str, **kwargs
    ) -> httpx.Response:
        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(4),
            wait=wait_exponential(multiplier=1, min=1, max=10),
            retry=retry_if_exception_type((httpx.HTTPError,)),
            reraise=True,
        ):
            with attempt:
                response = await client.get(url, **kwargs)
                if response.status_code in (429, 502, 503, 504):
                    raise httpx.HTTPStatusError(
                        f"Retryable status {response.status_code}",
                        request=response.request,
                        response=response,
                    )
                response.raise_for_status()
                return response
        raise RuntimeError("unreachable")

    @abstractmethod
    def stream(self, *, limit: int) -> AsyncIterator[NormalisedPosition]:
        """Yield positions normalised. Concretes implementent ce method."""
        raise NotImplementedError
        yield  # pragma: no cover

    async def run(self, *, limit: int, dry_run: bool = False) -> tuple[int, int, int]:
        """Iterate, batch upsert, return (yielded, inserted, skipped)."""
        sink = None if dry_run else SupabaseSink(self.settings)
        batch: list[NormalisedPosition] = []
        yielded = inserted = skipped = 0

        async for position in self.stream(limit=limit):
            batch.append(position)
            yielded += 1
            if len(batch) >= 50:
                if sink is not None:
                    ins, skp = await asyncio.to_thread(sink.upsert_positions, batch)
                    inserted += ins
                    skipped += skp
                batch.clear()
            if yielded >= limit:
                break

        if batch and sink is not None:
            ins, skp = await asyncio.to_thread(sink.upsert_positions, batch)
            inserted += ins
            skipped += skp

        log.info(
            "scraper_run_done",
            source=self.source,
            yielded=yielded,
            inserted=inserted,
            skipped=skipped,
            dry_run=dry_run,
        )
        return yielded, inserted, skipped
