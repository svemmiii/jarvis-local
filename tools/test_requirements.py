"""Resolve HA's own pinned optional packages for the disposable test installation."""

import json
from pathlib import Path

import homeassistant

base = Path(homeassistant.__file__).parent / "components"
todo = "frontend homeassistant http websocket_api conversation panel_custom weather light sensor binary_sensor todo persistent_notification onboarding auth repairs system_log analytics person file logger webhook network device_tracker mobile_app backup cloud assist_satellite assist_pipeline tts stt ffmpeg media_source infrared stream radio_frequency hassio recorder".split()
seen = set()
req = set()
while todo:
    key = todo.pop()
    if key in seen:
        continue
    seen.add(key)
    path = base / key / "manifest.json"
    if path.exists():
        manifest = json.loads(path.read_text())
        todo.extend(manifest.get("dependencies", []))
        req.update(manifest.get("requirements", []))
print("\n".join(sorted(req)))
