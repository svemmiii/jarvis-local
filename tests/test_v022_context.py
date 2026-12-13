"""X01/X02/X05. Reproduce the old cut-off via HA, check side effects at the boundary."""

from time import monotonic

import pytest
from test_household import create, grant, say
from test_v014 import bind
from test_v021_devices import dialogue

from custom_components.friday_local import encyclopedia
from custom_components.friday_local.const import MAX_SESSIONS
from custom_components.friday_local.context import Dialogs
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize(
    "kind, offset", [("remember", 0), ("public_status", -1), ("public_status", 0), ("select", 0)]
)
async def test_window_does_not_consume_a_confirmation(installed, monkeypatch, kind, offset):
    h, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(research_enabled=True, diagnostic_trace=True)
    cid = "window"
    ask = dialogue(installed, cid)
    lookups, calls = [], []

    async def lookup(term, lang):
        lookups.append((term, lang))
        return "Title", "Eine vollständige Beschreibung.", 302

    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    if kind == "select":
        lights = [create(h, "light", room, "Leselicht", room) for room in ("Atelier", "Büro")]
        await rt.catalog.rebuild()
        await grant(rt, owner.id, lights, "control")
        bind(h, "light", "turn_on turn_off", calls)
    turns = 0
    for i, boundary in enumerate((20, 40, 60, 100, 120), start=1):
        while turns < boundary + offset - 1:
            await ask("Hallo")
            turns += 1
        if kind == "remember":
            await ask(f"Merke dir die Notiz Fabel Nummer {i}")
        elif kind == "public_status":
            await ask("Recherchiere Ada Lovelace")
        else:
            await ask("Schalte das Leselicht " + ("ein" if i % 2 else "aus"))
        session = rt.dialogs.sessions[(owner.id, "assist:text", cid)]
        assert session.pending.get("type") == kind, (boundary, session.pending)
        turns += 1
        if kind == "remember":
            await ask("Ja")
            assert len(rt.journal.data["facts"]) == i
        elif kind == "public_status":
            assert "Wikipedia" in await ask("Ja") and len(lookups) == i - 1
            assert session.pending["type"] == "public_research"
            assert "curid=302" in await ask("Ja")
            assert lookups == [("ada lovelace", "de")] * i
            turns += 1
        else:
            await ask("Atelier")
            assert [r[:2] for r in calls] == [
                ("turn_on" if j % 2 == 0 else "turn_off", lights[0]) for j in range(i)
            ]
        assert not session.pending
        counts = len(rt.journal.data["facts"]), len(lookups), len(calls)
        await ask("Ja")
        assert counts == (len(rt.journal.data["facts"]), len(lookups), len(calls))
        turns += 2
    assert not rt.provider.calls
    assert [pair.sequence for pair in session.window] == list(range(turns - 19, turns + 1))
    assert session.turns == 20
    assert session.usage() <= 65536
    assert rt.traces[-1][1]["completed_pairs"] == 20


async def test_window_stop_expiry_switch_and_replay(installed, monkeypatch):
    from homeassistant.core import Context
    from test_runtime import message

    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(research_enabled=True, diagnostic_trace=True)
    cid = "stable"
    ask = dialogue(installed, cid)
    calls = []

    async def lookup(*args):
        calls.append(args)
        return ("Title", "Text.", 1)

    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    foreign = await h.auth.async_create_user("Guest")
    for mode in ("Nein", "Stopp", "Hallo", "expire", "foreign", "channel", "rights"):
        await ask("Recherchiere Ada Lovelace")
        await ask("Ja")
        sess = rt.dialogs.sessions[(user.id, "assist:text", cid)]
        assert sess.pending["type"] == "public_research"
        if mode == "expire":
            sess.pending["expires"] = monotonic() - 0.01
        elif mode == "channel":
            x = message(user, "Ja")
            x.device_id = "new-device"
            await rt.handle(x, cid)
        elif mode == "foreign":
            await rt.handle(message(foreign, "Ja"), cid)
        elif mode == "rights":
            rt.rights_revision += 1
        else:
            await ask(mode)
        await ask("Ja")
        assert not calls and not sess.pending
    await ask("Merke dir, dass ich kurze Antworten bevorzuge")
    sess.pending["expires"] = monotonic() - 0.01
    await ask("Ja")
    assert not rt.journal.data["facts"]
    await ask("Merke dir, dass ich kurze Antworten bevorzuge")
    slot = sess.pending
    await ask("ü" * 4097)
    assert sess.pending is slot
    request = Context(user_id=user.id)
    await say(h, entry, user.id, "Ja", cid, request)
    rev = rt.journal.data["revision"]
    assert len(rt.journal.data["facts"]) == 1
    await say(h, entry, user.id, "Ja", cid, request)
    assert rt.journal.data["revision"] == rev
    assert "kurz" in (await ask("Was weißt du über mich?")).lower()
    await ask("Recherchiere Photosynthese")
    assert sess.pending
    await rt.close()
    assert not sess.window and not sess.pending and not rt.dialogs.sessions


async def test_capacity_protects_active_references_and_context(monkeypatch):
    from types import SimpleNamespace

    from custom_components.friday_local import context

    now = [monotonic()]
    monkeypatch.setattr(context, "monotonic", lambda: now[0])
    dialogs = Dialogs()
    assert MAX_SESSIONS == 32
    for i in range(32):
        s = dialogs.get(i, 600)
        s.pending = {"type": "public_research", "expires": now[0] + 300}
        s.remember("history", (i,))
        s.updated = now[0]
    now[0] += 121
    with pytest.raises(Rejected, match="busy"):
        dialogs.get(33, 600)
    assert len(dialogs.sessions) == 32 and all(s.pending for s in dialogs.sessions.values())
    with pytest.raises(Rejected, match="capacity"):
        s.remember("bad", "x" * 65536)
    assert "bad" not in s.refs and s.pending
    s.remember("history", ("a",))
    with pytest.raises(Rejected, match="capacity"):
        s.remember("history", "ü" * 65536)
    assert s.recall("history") == ("a",)
    now[0] += 180
    dialogs.prune(600)
    assert not s.pending and s.recall("history")
    actor = SimpleNamespace(users=(), shared=False)
    s.pending = {"type": "select", "expires": now[0] + 45}
    slot = s.start_turn(actor, "de", 1, 600, now[0])
    s.complete(slot, None, 1)
    expiry = s.pending["expires"]
    now[0] += 30
    s.complete(s.start_turn(actor, "de", 1, 600, now[0]), None, 1)
    assert s.pending["expires"] == expiry
    now[0] += 15
    s.expire(now[0], 600)
    assert not s.pending
    now[0] += 1800
    dialogs.prune(600)
    assert not dialogs.sessions


async def test_diagnostics_do_not_repeat_an_inventory(installed, monkeypatch):
    from custom_components.friday_local import router

    h, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True)
    lamp = create(h, "light", "panel", "Lichtbogen", value="off")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp], "control")
    log = []
    bind(h, "light", "turn_on turn_off", log)
    ask = dialogue(installed)

    async def broad(*args, **kwargs):
        raise AssertionError("unexpected full scan")

    monkeypatch.setattr(router, "candidates", broad)
    await ask("Schalte den Lichtbogen ein")
    assert len(log) == 1 and rt.traces[-1][1]["target_index"] == "exact"
    await ask("Wieder aus")
    assert len(log) == 2
    await ask("Merke dir, dass ich kurze Antworten bevorzuge")
    await ask("Ja")
    assert "kurz" in (await ask("Was weißt du über mich?")).lower()
    assert "ausgeschaltet" in await ask("Ist Lichtbogen aus?")
    await grant(rt, owner.id, [lamp], "block")
    await ask("Schalte den Lichtbogen ein")
    assert len(log) == 2 and rt.last_error == "no_target"
