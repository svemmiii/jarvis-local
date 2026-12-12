"""Opt-in live test. Only three fixed public topics, no HA credentials or private inputs."""

import argparse
import asyncio
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from custom_components.friday_local.encyclopedia import lookup
from custom_components.friday_local.model import Rejected


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Send three public German Wikipedia queries")
    if not parser.parse_args().live:
        print("No traffic. Use --live to test Wikipedia.")
        return 0
    failed = False
    for term in ("photosynthese", "interferometrie", "ada lovelace"):
        try:
            title, summary, page = await lookup(term, "de")
        except Rejected as exc:
            print(term, exc.key, type(exc.__cause__).__name__)
            failed = True
            continue
        if not (title and summary and isinstance(page, int) and page > 0):
            failed = True
            print(term, "missing data")
            continue
        print(
            datetime.now(UTC).isoformat(),
            term,
            title,
            "https://de.wikipedia.org/?curid=" + str(page),
            len(summary.encode()),
            "extract bytes",
        )
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
