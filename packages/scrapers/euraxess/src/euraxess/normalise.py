from __future__ import annotations

import re
from datetime import UTC, date, datetime
from typing import Any

from .config import Settings
from .dedup import position_hash
from .models import NormalisedPosition

_STIPEND_RE = re.compile(
    r"(?P<currency>EUR|EUROS?|€|GBP|£|USD|\$|CHF)\s*"
    r"(?P<amount>\d[\d.,\s ]*\d|\d)",
    flags=re.IGNORECASE,
)

_PER_MONTH_RE = re.compile(r"per\s*month|/\s*month|/\s*mois|monatlich", flags=re.IGNORECASE)
_PER_YEAR_RE = re.compile(r"per\s*year|/\s*year|annuel|/\s*an\b|yearly", flags=re.IGNORECASE)


def _parse_amount(raw: str) -> float | None:
    cleaned = raw.replace(" ", "").replace(" ", "")
    if not cleaned:
        return None
    if "," in cleaned and "." in cleaned:
        if cleaned.rindex(",") > cleaned.rindex("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        parts = cleaned.split(",")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
            cleaned = cleaned.replace(",", "")
        else:
            cleaned = cleaned.replace(",", ".")
    elif "." in cleaned:
        parts = cleaned.split(".")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
            cleaned = cleaned.replace(".", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _currency_to_chf(currency: str, amount: float, settings: Settings) -> float | None:
    cur = currency.upper()
    if cur in {"EUR", "EURO", "EUROS", "€"}:
        return amount * settings.eur_to_chf
    if cur in {"GBP", "£"}:
        return amount * settings.gbp_to_chf
    if cur in {"USD", "$"}:
        return amount * settings.usd_to_chf
    if cur == "CHF":
        return amount
    return None


def parse_stipend_to_chf_per_month(text: str | None, settings: Settings) -> float | None:
    if not text:
        return None
    m = _STIPEND_RE.search(text)
    if not m:
        return None
    amount = _parse_amount(m.group("amount"))
    if amount is None:
        return None
    chf = _currency_to_chf(m.group("currency"), amount, settings)
    if chf is None:
        return None
    if _PER_YEAR_RE.search(text) and not _PER_MONTH_RE.search(text):
        chf = chf / 12.0
    return round(chf, 2)


def parse_iso_date(value: Any) -> date | None:
    if value is None:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, (int, float)):
        ts = float(value)
        if ts > 10_000_000_000:
            ts /= 1000.0
        return datetime.fromtimestamp(ts, tz=UTC).date()
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%Y%m%d"):
            try:
                return datetime.strptime(text[:19], fmt).date()
            except ValueError:
                continue
        try:
            return datetime.fromisoformat(text.replace("Z", "+00:00")).date()
        except ValueError:
            return None
    return None


def parse_iso_datetime(value: Any) -> datetime | None:
    d = parse_iso_date(value)
    if d is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=UTC)
    return datetime(d.year, d.month, d.day, tzinfo=UTC)


def make_normalised(
    *,
    source_id: str,
    title: str,
    url: str,
    description: str | None,
    country: str | None,
    institution: str | None,
    disciplines: list[str],
    stipend_raw: str | None,
    language: str | None,
    deadline: date | None,
    posted_at: datetime | None,
    raw: dict[str, Any],
    settings: Settings,
) -> NormalisedPosition:
    chf = parse_stipend_to_chf_per_month(stipend_raw, settings)
    return NormalisedPosition(
        source="euraxess",
        source_id=source_id,
        hash=position_hash("euraxess", source_id, title, deadline),
        title=title.strip(),
        description=description,
        country=country,
        institution=institution,
        disciplines=disciplines,
        stipend_chf=chf,
        stipend_raw=stipend_raw,
        language=language,
        deadline=deadline,
        posted_at=posted_at,
        url=url,
        raw=raw,
    )
