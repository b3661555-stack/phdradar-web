from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field, HttpUrl


class NormalisedPosition(BaseModel):
    """Schema cible pour la table public.positions."""

    source: str = Field(default="euraxess")
    source_id: str
    hash: str
    title: str
    description: str | None = None
    country: str | None = None
    institution: str | None = None
    disciplines: list[str] = Field(default_factory=list)
    stipend_chf: float | None = None
    stipend_raw: str | None = None
    language: str | None = None
    deadline: date | None = None
    posted_at: datetime | None = None
    url: HttpUrl
    raw: dict[str, Any] | None = None

    def to_supabase_row(self) -> dict[str, Any]:
        row = self.model_dump()
        row["url"] = str(row["url"])
        if row.get("deadline") is not None:
            row["deadline"] = row["deadline"].isoformat()
        if row.get("posted_at") is not None:
            row["posted_at"] = row["posted_at"].isoformat()
        return row
