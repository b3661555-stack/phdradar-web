from __future__ import annotations

from collections.abc import Iterable

from supabase import Client, create_client

from .config import Settings
from .logging_setup import get_logger
from .models import NormalisedPosition

log = get_logger(__name__)


class SupabaseSink:
    """Upsert client thin wrapper. supabase-py is synchronous; on l'appelle dans un thread."""

    def __init__(self, settings: Settings) -> None:
        self._client: Client = create_client(settings.supabase_url, settings.supabase_service_key)

    def upsert_positions(self, positions: Iterable[NormalisedPosition]) -> tuple[int, int]:
        rows = [p.to_supabase_row() for p in positions]
        if not rows:
            return 0, 0
        # on_conflict=hash -> dedup naturel quand le scraper retourne des doublons
        result = (
            self._client.table("positions")
            .upsert(rows, on_conflict="hash", ignore_duplicates=False)
            .execute()
        )
        inserted = len(result.data or [])
        skipped = len(rows) - inserted
        log.info("supabase_upsert", inserted=inserted, skipped=skipped, total=len(rows))
        return inserted, skipped
