from __future__ import annotations

import hashlib
from datetime import date


def position_hash(source: str, source_id: str, title: str, deadline: date | None) -> str:
    """Hash stable pour dedup exact entre runs."""
    deadline_str = deadline.isoformat() if deadline else ""
    payload = f"{source}|{source_id}|{title.strip().lower()}|{deadline_str}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
