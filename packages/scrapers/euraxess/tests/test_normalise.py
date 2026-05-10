from __future__ import annotations

from datetime import date

import pytest

from euraxess.config import Settings
from euraxess.dedup import position_hash
from euraxess.normalise import (
    make_normalised,
    parse_iso_date,
    parse_stipend_to_chf_per_month,
)


@pytest.fixture
def settings() -> Settings:
    return Settings(
        supabase_url="https://x.supabase.co",
        supabase_service_key="key",
        eur_to_chf=0.95,
        gbp_to_chf=1.10,
        usd_to_chf=0.88,
        base_url="https://euraxess.ec.europa.eu",
        max_pages=1,
        page_size=10,
        http_timeout_seconds=10.0,
        user_agent="ua",
        log_level="INFO",
    )


@pytest.mark.parametrize(
    "raw, expected_min, expected_max",
    [
        ("EUR 2,500 per month", 2300.0, 2500.0),
        ("CHF 4500 / mois", 4500.0, 4500.0),
        ("GBP 19237 per year", 1700.0, 1900.0),
        ("USD 30000 / year", 2100.0, 2300.0),
    ],
)
def test_parse_stipend_to_chf(raw: str, expected_min: float, expected_max: float, settings: Settings) -> None:
    chf = parse_stipend_to_chf_per_month(raw, settings)
    assert chf is not None
    assert expected_min <= chf <= expected_max


def test_parse_stipend_returns_none_when_missing(settings: Settings) -> None:
    assert parse_stipend_to_chf_per_month(None, settings) is None
    assert parse_stipend_to_chf_per_month("competitive", settings) is None


def test_parse_iso_date_handles_formats() -> None:
    assert parse_iso_date("2026-09-30") == date(2026, 9, 30)
    assert parse_iso_date("30/09/2026") == date(2026, 9, 30)
    assert parse_iso_date("2026-09-30T10:00:00Z") == date(2026, 9, 30)
    assert parse_iso_date("") is None
    assert parse_iso_date(None) is None


def test_position_hash_is_deterministic_and_collisions_safe() -> None:
    a = position_hash("euraxess", "abc", "PhD in NLP", date(2026, 9, 30))
    b = position_hash("euraxess", "abc", "PhD in NLP", date(2026, 9, 30))
    c = position_hash("euraxess", "abc", "PhD in NLP", date(2026, 10, 1))
    assert a == b
    assert a != c


def test_make_normalised_builds_valid_row(settings: Settings) -> None:
    pos = make_normalised(
        source_id="abc-123",
        title=" PhD in NLP ",
        url="https://euraxess.ec.europa.eu/jobs/abc-123",
        description="Description",
        country="Switzerland",
        institution="EPFL",
        disciplines=["Computer Science"],
        stipend_raw="CHF 4500 per month",
        language="en",
        deadline=date(2026, 9, 30),
        posted_at=None,
        raw={},
        settings=settings,
    )
    row = pos.to_supabase_row()
    assert row["source"] == "euraxess"
    assert row["source_id"] == "abc-123"
    assert row["title"] == "PhD in NLP"
    assert row["stipend_chf"] == pytest.approx(4500.0)
    assert row["deadline"] == "2026-09-30"
    assert isinstance(row["hash"], str) and len(row["hash"]) == 64
