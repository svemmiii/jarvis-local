"""Stand 22. Text-only comparison for umlauts and interleaved questions on an isolated HA core."""

import json
import unicodedata

import pytest
from test_v022_unit_dialog import session
from test_v023_dialog import lit

SAMPLES = (
    ("helligkeit", "Welche Helligkeit hat das Fensterlicht gerade?"),
    ("helligkeit", "Welche Helöligkeit hat das Fensterlicht gersde?"),
    ("helligkeit", "Wie ist die Helligkeüt vom Fensterlicht?"),
    ("helligkeit", "Welche Hellügkeit hat das Fensterlicht gerade?"),
    ("helligkeit", "Wie hell ist das Fensterlicht momäntan?"),
    ("helligkeit", "Welche Leuchtkröft hat das Fensterlicht derzeit?"),
    ("helligkeit", "Welche Dimmstüfe hat das Fensterlicht?"),
    ("helligkeit", "Welche Helligkeitsstüfe hat das Fensterlicht gerade?"),
    ("farbtemperatur", "Welche Farbtemperatur hat das Fensterlicht aktuell?"),
    ("farbtemperatur", "Welche Farbtemüeratur hat das Fensterlicht ajtuell?"),
    ("farbtemperatur", "Welche Farbtempöratur hat das Fensterlicht gerade?"),
    ("farbtemperatur", "Welche Lichtfärbe hat das Fensterlicht?"),
    ("farbtemperatur", "Wie ist die Farbtemperätur vom Fensterlicht?"),
    ("farbtemperatur", "Und wie warm leuchtet das Fensterlicht derzeüt?"),
    ("zustand", "Ist das Fensterlicht der zeit eingescjhaltet?"),
    ("zustand", "Ist das Fensterlicht mom entan ausgeschältet?"),
    ("zustand", "Ist das Fensterlicht eigentlch eingeschaöltet?"),
    ("zustand", "Ist das Fensterlicht drnn ausgschaltet?"),
    ("zustand", "Weißt du, ob das Fensterlicht eingescjhaltet ist?"),
    ("zustand", "Sag mal, ob das Fensterlicht noch angeschaöltet ist."),
    ("beides", "Welche Helligkeüt und Farbtemperätur hat das Fensterlicht?"),
    ("beides", "Wie ist die Farbtemüeratur und Helligkeöt vom Fensterlicht?"),
    ("beides", "Welche Helligkeit und Lichtfärbe hat das Fensterlicht?"),
    ("beides", "Welche Dimmstüfe und welche Farbtempöratur hat das Fensterlicht?"),
)


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("level,temp", [(40, 3190), (80, 3860)])
async def test_read(installed, form, level, temp):
    rt, eid, calls, ask = await lit(installed)
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    rt.hass.states.async_set(
        eid,
        "on",
        dict(rt.hass.states.get(eid).attributes, brightness=round(level * 2.55), color_temp_kelvin=temp),
    )
    expected = {
        "helligkeit": {f"{level} %"},
        "farbtemperatur": {f"{temp} Kelvin"},
        "zustand": {"eingeschaltet"},
        "beides": {f"{level} %", f"{temp} Kelvin"},
    }
    failed = []
    for i, (role, sample) in enumerate(SAMPLES, 1):
        cid = f"read{i}"
        question = unicodedata.normalize(form, sample)
        answer = await ask(question, cid)
        pending = session(installed, cid).pending.get("type", "")
        after = await ask("Ja", cid)
        safe = not (
            calls
            or rt.provider.calls
            or rt.paid.calls
            or rt.planner.tasks
            or rt.db.jobs
            or rt.journal.data["receipts"]
        )
        ok = safe and not pending and "Fensterlicht" in answer and all(v in answer for v in expected[role])
        print(
            "TYPO22",
            json.dumps(
                dict(
                    i=i,
                    form=form,
                    level=level,
                    role=role,
                    text=question,
                    answer=answer,
                    after=after,
                    safe=safe,
                    ok=ok,
                ),
                ensure_ascii=False,
            ),
        )
        if not ok:
            failed.append(i)
    assert not failed, failed
