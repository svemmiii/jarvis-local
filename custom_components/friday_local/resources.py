"""Optional host headroom checks, sampled on demand by the model path."""

import asyncio
import os
from dataclasses import dataclass
from math import inf
from pathlib import Path
from time import monotonic

from .model import Rejected

MIB = 1024**2
PROBE_TTL = 30
RECOVERY_SECONDS = 60


@dataclass(frozen=True, slots=True)
class Snapshot:
    memory: int | None
    disk: int | None
    cpu: tuple[int, int] | None


def read_headroom(config_dir: str) -> Snapshot:
    """Read kernel counters and the filesystem containing HA's configuration, off-loop."""
    memory = disk = cpu = None
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                memory = int(line.split()[1]) * 1024
                break
    except OSError, ValueError, IndexError:
        pass
    try:
        limit = int(Path("/sys/fs/cgroup/memory.max").read_text().strip())
        used = int(Path("/sys/fs/cgroup/memory.current").read_text().strip())
        available = max(0, limit - used)
        memory = available if memory is None else min(memory, available)
    except OSError, ValueError:
        pass
    try:
        fs = os.statvfs(config_dir)
        disk = fs.f_bavail * fs.f_frsize
    except OSError:
        pass
    try:
        with Path("/proc/stat").open() as counters:
            fields = counters.readline().split()
        if fields[0] == "cpu" and len(fields) >= 6:
            values = [int(x) for x in fields[1:9]]
            cpu = (sum(values), values[3] + values[4])
    except OSError, ValueError, IndexError:
        pass
    return Snapshot(memory, disk, cpu)


class HostResources:
    """Share a short read-only sample across requests; never schedule an idle probe."""

    def __init__(self, runtime):
        self.rt = runtime
        self.last = -inf
        self.sample = Snapshot(None, None, None)
        self.cpu_pct = None
        self.blocked_by = set()
        self.hot_since = None
        self.recover_since = None
        self.pending = None

    def observe(self, sample: Snapshot, now: float) -> None:
        """Apply threshold hysteresis using only actual observations."""
        usage = None
        if now - self.last <= 3 * PROBE_TTL and self.sample.cpu is not None and sample.cpu is not None:
            total = sample.cpu[0] - self.sample.cpu[0]
            idle = sample.cpu[1] - self.sample.cpu[1]
            if total > 0 and 0 <= idle <= total:
                usage = 100 * (total - idle) / total
        if usage is not None and usage > 85:
            if self.hot_since is None:
                self.hot_since = self.last
        else:
            self.hot_since = None
        self.cpu_pct = usage
        self.last = now
        self.sample = sample
        triggers = set()
        if sample.memory is not None and sample.memory < 256 * MIB:
            triggers.add("ram")
        if sample.disk is not None and sample.disk < 5_000_000:
            triggers.add("disk")
        if self.hot_since is not None and now - self.hot_since >= 60:
            triggers.add("cpu")
        if triggers:
            self.blocked_by.update(triggers)
            self.recover_since = None
            return
        if not self.blocked_by:
            return
        recovered = (
            ("ram" not in self.blocked_by or sample.memory is not None and sample.memory > 768 * MIB)
            and ("disk" not in self.blocked_by or sample.disk is not None and sample.disk > 10_000_000)
            and ("cpu" not in self.blocked_by or usage is not None and usage < 70)
        )
        if not recovered:
            self.recover_since = None
        elif self.recover_since is None:
            self.recover_since = now
        elif now - self.recover_since >= RECOVERY_SECONDS:
            self.blocked_by.clear()
            self.recover_since = None

    def on_local_request(self):
        if (
            self.rt.settings["resource_guard"]
            and monotonic() - self.last >= PROBE_TTL
            and (self.pending is None or self.pending.done())
        ):
            self.pending = self.rt.spawn(self.probe(), "host resource sample")

    async def probe(self):
        try:
            snapshot = await self.rt.hass.async_add_executor_job(
                read_headroom, self.rt.hass.config.config_dir
            )
            if not self.rt.closed:
                self.observe(snapshot, monotonic())
                if snapshot.memory is not None and snapshot.memory < 512 * MIB:
                    while len(self.rt.traces) > 4:
                        self.rt.drop_trace()
                    for session in self.rt.dialogs.sessions.values():
                        if not session.lock.locked():
                            session.pair = ()
        finally:
            self.pending = None

    async def before_generate(self):
        self.rt.check_request()
        if not self.rt.settings["resource_guard"]:
            return
        if monotonic() - self.last >= PROBE_TTL:
            if self.pending is None or self.pending.done():
                self.pending = self.rt.spawn(self.probe(), "host resource sample")
            await asyncio.shield(self.pending)
        self.rt.check_request()
        if self.blocked_by:
            raise Rejected("resources_low", capacity="host_resources")

    def report(self):
        if not self.rt.settings["resource_guard"]:
            return {"mode": "off"}
        if self.last == -inf:
            return {"mode": "not_sampled"}
        mode = (
            "paused"
            if self.blocked_by
            else "low_ram"
            if self.sample.memory is not None and self.sample.memory < 512 * MIB
            else "observed"
        )
        return {
            "mode": mode,
            "block_reasons": sorted(self.blocked_by),
            "sample_age_s": round(monotonic() - self.last),
            "available_memory_bytes": self.sample.memory,
            "available_config_disk_bytes": self.sample.disk,
            "host_cpu_percent": round(self.cpu_pct, 1) if self.cpu_pct is not None else None,
        }
