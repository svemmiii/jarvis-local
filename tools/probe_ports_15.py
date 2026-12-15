"""Repeat the actual authenticated preview against freshly started HA processes.

In an isolated test directory with the project's pinned HA dependencies:
PYTHONPATH=tools/green_app:tests python -m pytest -c pyproject.toml -p conftest -n 4 -q tools/probe_ports_15.py
"""

import pytest
from test_personality import test_live_style_preview_uses_fictitious_data as _preview
from test_v023_http_port import assert_exclusive


@pytest.mark.parametrize("iteration", range(48))
async def test_concurrent_style(installed, iteration):
    hass, _, _ = installed
    address = ("127.0.0.1", hass.http.server_port)
    assert_exclusive(address)
    await _preview(installed)
    assert_exclusive(address)
