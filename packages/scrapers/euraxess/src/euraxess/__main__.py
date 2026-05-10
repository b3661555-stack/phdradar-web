from __future__ import annotations

import argparse
import asyncio
import sys

from .config import Settings
from .euraxess import EuraxessScraper
from .logging_setup import configure_logging, get_logger


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scraper Euraxess pour PhDRadar.")
    parser.add_argument("--limit", type=int, default=200, help="Nombre max de positions a yielder.")
    parser.add_argument("--dry-run", action="store_true", help="Ne pas ecrire dans Supabase.")
    parser.add_argument("--log-level", default=None, help="Override LOG_LEVEL.")
    return parser.parse_args(argv)


async def _async_main(args: argparse.Namespace) -> int:
    settings = Settings.from_env()
    configure_logging(args.log_level or settings.log_level)
    log = get_logger("euraxess.cli")
    log.info("euraxess_start", limit=args.limit, dry_run=args.dry_run)
    scraper = EuraxessScraper(settings)
    yielded, inserted, skipped = await scraper.run(limit=args.limit, dry_run=args.dry_run)
    log.info("euraxess_done", yielded=yielded, inserted=inserted, skipped=skipped)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        return asyncio.run(_async_main(args))
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        configure_logging("ERROR")
        get_logger("euraxess.cli").error("euraxess_fatal", error=str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
