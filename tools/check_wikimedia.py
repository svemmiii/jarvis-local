"""Run one optional Wikipedia integration check with a public, fixed synthetic test query."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from custom_components.friday_local.encyclopedia import lookup
from custom_components.friday_local.model import Rejected


async def main():
    try:
        title, summary, page = await lookup("photosynthese", "de")
    except Rejected as exc:
        print("Wikimedia check:", exc.key)
        return 1
    print(title, "https://de.wikipedia.org/?curid=" + str(page), len(summary.encode()), "extract bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
