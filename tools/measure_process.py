"""Sample a running HA process from Linux procfs. Writes aggregate JSON to stdout."""

from __future__ import annotations

import argparse
import csv
import json
import os
from contextlib import nullcontext
from pathlib import Path
from time import monotonic, sleep


def sample(pid: int) -> tuple[int, int, int | None, int]:
    proc = Path("/proc") / str(pid)
    # A Linux comm can contain spaces and closing parentheses.
    stat = (proc / "stat").read_text().rsplit(")", 1)[1].split()
    rss = next(line for line in (proc / "status").read_text().splitlines() if line.startswith("VmRSS:"))
    try:
        pss_line = next(
            line for line in (proc / "smaps_rollup").read_text().splitlines() if line.startswith("Pss:")
        )
        pss = int(pss_line.split()[1])
    except (PermissionError, FileNotFoundError, StopIteration):
        pss = None
    return int(stat[11]) + int(stat[12]), int(rss.split()[1]), pss, int(stat[19])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pid", type=int)
    parser.add_argument("--seconds", type=int, default=600)
    parser.add_argument("--interval", type=float, default=5.0)
    parser.add_argument("--series", type=Path, help="Record each sample to a new CSV; refuse to overwrite.")
    args = parser.parse_args()
    if args.pid <= 0 or args.seconds < 1 or not 0.1 <= args.interval <= args.seconds:
        parser.error("Use a positive PID, duration >= 1 s and interval between 0.1 s and the duration.")
    start = monotonic()
    ticks, rss, pss, birth = sample(args.pid)
    first_ticks = ticks
    first_rss = rss
    total_rss = peak = total_pss = count = count_pss = 0
    file_context = args.series.open("x", encoding="utf-8", newline="") if args.series else nullcontext()
    with file_context as series:
        writer = csv.writer(series) if series else None
        if writer:
            writer.writerow(("elapsed_s", "cpu_ticks", "rss_kib", "pss_kib"))
        while True:
            count += 1
            total_rss += rss
            peak = max(peak, rss)
            if pss is not None:
                total_pss += pss
                count_pss += 1
            if writer:
                writer.writerow((round(monotonic() - start, 3), ticks - first_ticks, rss, pss))
                series.flush()
            remaining = start + args.seconds - monotonic()
            if remaining <= 0:
                break
            sleep(min(args.interval, remaining))
            ticks, rss, pss, current_birth = sample(args.pid)
            if current_birth != birth:
                raise SystemExit("Target process restarted. Start a new series for the new PID.")
    elapsed = monotonic() - start
    result = {
        "elapsed_s": round(elapsed, 2),
        "samples": count,
        "cpu_pct_one_core": round(100 * (ticks - first_ticks) / os.sysconf("SC_CLK_TCK") / elapsed, 3),
        "mean_rss_kib": round(total_rss / count),
        "peak_observed_rss_kib": peak,
        "start_rss_kib": first_rss,
        "end_rss_kib": rss,
        "mean_pss_kib": round(total_pss / count) if count_pss == count else None,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
