"""Green lab evidence, thresholds and fail-closed controls, without running a hardware test."""

import json
import subprocess
import sys
from copy import deepcopy

import pytest
import yaml

from tools import check_green as lab
from tools import package_green

OPTIONS = dict(
    separates_testgeraet=True, profil="vorpruefung", haos_version="16.3", core_version="2026.12.2"
)


def test_supervisor_contract():
    config = yaml.safe_load((package_green.APP / "app.yaml").read_text())
    assert config["machine"] == ["green"] and config["arch"] == ["aarch64"]
    assert config["boot"] == "manual_only" and config["startup"] == "once"
    assert config["map"] == [dict(type="app_config", read_only=False)]
    assert not any(config[k] for k in ("host_network", "homeassistant_api", "hassio_api", "docker_api"))
    assert set(config["schema"]["profil"][5:-1].split("|")) == set(lab.CHECKS) == lab.PROFILES
    assert {p.split("/")[-1] for p in lab.PREFLIGHT} == set(package_green.RUNS)
    with pytest.raises(ValueError):
        lab.authorize(config["options"], "Linux", "aarch64", "Home Assistant Green")
    lab.authorize(OPTIONS, "Linux", "aarch64", "Home Assistant Green")


@pytest.mark.parametrize(
    ("arch", "board", "changed"),
    [
        ("x86_64", None, {}),
        ("aarch64", "Raspberry Pi 5", {}),
        ("aarch64", None, dict(separates_testgeraet=1)),
        ("aarch64", None, dict(profil="quick")),
        ("aarch64", None, dict(core_version="")),
        ("aarch64", None, dict(haos_version="../x")),
    ],
)
def test_refuse(arch, board, changed):
    with pytest.raises(ValueError):
        lab.authorize(OPTIONS | changed, "Linux", arch, board)


def test_loopback(tmp_path, monkeypatch):
    monkeypatch.setenv("SUPERVISOR_TOKEN", "never-inherited")
    env = lab.sandbox_env(tmp_path, package_green.APP)
    assert "SUPERVISOR_TOKEN" not in env
    # Invoke the audit hook directly, with no external connection attempt.
    code = """import sys,socket
assert sys.friday_lab_loopback
with socket.socket() as sock:
    sys.audit('socket.connect',sock,('127.0.0.1',1))
    try:
        sys.audit('socket.connect',sock,('192.0.2.1',1))
    except PermissionError:
        pass
    else:
        raise AssertionError
"""
    subprocess.run([sys.executable, "-c", code], env=env, cwd=tmp_path, check=True, timeout=10)


def resource(enabled):
    result = dict(
        enabled=enabled,
        standard=True,
        phase="resources",
        targets=1000,
        dispatch=25 * enabled,
        startup_s=2 + 0.1 * enabled,
        idle_calls=0,
        before=dict(bytes=10),
        after=dict(bytes=90),
        reloads=[[1, 2]] * 10 if enabled else [],
    )
    for name in lab.BUDGET:
        result[name] = dict(
            seconds=max(1, lab.DURATIONS[name]),
            cpu_s=0,
            children=0,
            pss=None,
            rss=dict(n=122, p50=100000000, maximum=100000000),
        )
    result["peak"].update(
        state_events=1000,
        registry_events=998,
        held=enabled,
        simulated_timeout=enabled,
        switch_ms=12,
        reads_ms=dict(n=20, p95=20),
    )
    result["normal"]["timing_ms"] = dict(n=100, p95=12)
    return result


@pytest.mark.parametrize(
    ("phase", "threshold"), [("idle", 30000000), ("normal", 60000000), ("peak", 100000000)]
)
def test_ram_budget(phase, threshold):
    base, active = resource(False), resource(True)
    for extra, ok in ((threshold - 1, True), (threshold, False)):
        active[phase]["rss"].update(p50=100000000 + extra, maximum=100000000 + extra)
        assert lab.diff_pair(base, active)["passed"] is ok


def test_limits_and_order():
    pair = {"base": resource(False), "friday": resource(True)}
    runs = [{k: deepcopy(pair[k]) for k in seq} for seq in lab.SEQUENCE]
    assert lab.resources_result(runs)["passed"]
    with pytest.raises(ValueError):
        lab.resources_result([pair] * 3)
    b = runs[0]["friday"]
    b["idle"]["cpu_s"] = 3
    assert not lab.resources_result(runs)["passed"]
    b["idle"]["cpu_s"] = 0
    b["normal"]["timing_ms"]["p95"] = 250
    assert not lab.resources_result(runs)["passed"]
    b["normal"]["seconds"] = 599.99
    with pytest.raises(ValueError):
        lab.resources_result(runs)
    b["normal"]["seconds"] = 600
    b["standard"] = False
    with pytest.raises(ValueError):
        lab.resources_result(runs)


def test_duration_no_shortcut():
    samples = [json.dumps(dict(index=i, elapsed=i * 60, lag_s=0, VmRSS=500)) for i in range(1, 2161)]
    lab.validate_samples(iter(samples))
    for seq in (samples[:-1], samples + samples[:1], samples[1:]):
        with pytest.raises(ValueError):
            lab.validate_samples(iter(seq))
    with pytest.raises(ValueError):
        lab.endurance_result([{}])


def test_series_no_shortcut():
    data = dict(
        plan=lab.shared.steps(False),
        single_peak=False,
        ha="test",
        source_sha256="hash",
        machine="aarch64",
        system="Linux",
        unchanged=True,
        finished=True,
        passed=True,
        series_passed=True,
    )
    data["stages"] = [
        dict(label=k, passed=True, complete=True, exit=0, result=dict(passed=True)) for k in data["plan"]
    ]
    assert lab.validate_series(data, "test", "hash")
    data["stages"][-1]["exit"] = 1
    assert not lab.validate_series(data, "test", "hash")
    for changes in (dict(machine="x86_64"), dict(single_peak=True), dict(stages=data["stages"][:-1])):
        with pytest.raises(ValueError):
            lab.validate_series(data | changes, "test", "hash")


def test_incomplete_control():
    with pytest.raises(ValueError):
        lab.validate_control(
            dict(
                ha="test", source_sha256="hash", machine="aarch64", plan="reference", limit_ms=50, runs=[]
            ),
            "test",
            "hash",
        )
