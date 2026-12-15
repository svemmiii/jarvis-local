"""R23-10/11. Check stored facts, job identities and receipts through HA Assist."""

from copy import deepcopy
from time import monotonic, time

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from probe_personal_023 import remember
from test_history import payload
from test_household import say
from test_v014 import lamp
from test_v021_devices import dialogue
from test_v022_interpreter import selection
from test_v022_job_dialog import pair
from test_v022_unit_dialog import session
from test_v023_meaning import server

from custom_components.friday_local import encyclopedia, memory
from custom_components.friday_local.intents import clean
from custom_components.friday_local.schedule import timer_transition


@pytest.mark.parametrize(
    ("fact", "question", "forget", "value"),
    [
        (
            "ich trinke am liebsten Holundersaft",
            "Was ist mein Lieblingsgetränk?",
            "was ich am liebsten trinke",
            "Holundersaft",
        ),
        (
            "ich am liebsten gebackene Auberginen esse",
            "Was esse ich am liebsten?",
            "mein Lieblingsessen",
            "Auberginen",
        ),
        (
            "meine Lieblingsstadt Sevilla ist",
            "Weißt du noch, welche Stadt ich am liebsten mag?",
            "welche Stadt ich am liebsten mag",
            "Sevilla",
        ),
        (
            "mein Lieblingsgetränk ist Eistee",
            "Was trinke ich am liebsten?",
            "was ich am liebsten trinke",
            "Eistee",
        ),
        (
            "meine Lieblingsblume eine Nelke ist",
            "Welche Blume mag ich am liebsten?",
            "welche Blume ich am liebsten mag",
            "Nelke",
        ),
    ],
)
async def test_local_preference(installed, fact, question, forget, value):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt)
    await remember(ask, rt, fact)
    await remember(ask, rt, "mein Reiseziel Neapel ist")
    assert value in await ask(question)
    original = deepcopy(rt.journal.data["facts"])
    assert "Neapel" not in await ask(question)
    await ask("Vergiss nicht, " + forget)
    await ask("Vergiss bitte " + forget + " nicht")
    assert rt.journal.data["facts"] == original
    await ask("Vergiss bitte, " + forget)
    remaining = {key: row for key, row in original.items() if "Neapel" in row["text"]}
    assert len(remaining) == 1 and rt.journal.data["facts"] == remaining
    assert "keine bestätigte" in await ask(question)
    assert not calls and not request.called


async def test_address_uses_only_confirmed_preference(installed):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt)
    await ask("Nenn mich Lotte")
    assert "Lotte" not in await ask("Wie sollst du mich nennen?")
    assert not rt.journal.data["facts"]
    await ask("Nenn mich Lotte")
    await ask("Ja")
    assert "Lotte" in await ask("Wie nennst du mich?")
    rt.settings["memory_read"] = False
    assert "Lotte" not in await ask("Wie nennst du mich?")
    rt.settings["memory_read"] = True
    await ask("Vergiss Lotte")
    assert not rt.journal.data["facts"]
    assert "Lotte" not in await ask("Wie sprichst du mich an?")
    assert not calls and not request.called


async def two_notes(installed):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt)
    await remember(ask, rt, "ich am liebsten Kakao trinke")
    await remember(ask, rt, "mein Lieblingsgetränk Zitronenwasser ist")
    return rt, calls, ask, request


DRINK = "Was trinke ich am liebsten?"
FORGET = "Vergiss bitte, was ich am liebsten trinke"


async def test_resolve_duplicates_then_reload(installed):
    h, entry, owner = installed
    rt, calls, ask, request = await two_notes(installed)
    before = deepcopy(rt.journal.data["facts"])
    prompt = await ask(DRINK)
    assert "mehrere" in prompt and "Kakao" in prompt and "Zitronenwasser" in prompt, prompt
    slot = session(installed).pending
    assert slot["type"] == "note_choice" and not any(w in str(slot) for w in ("Kakao", "Zitronenwasser"))
    assert tuple(before) == slot["choices"] and 0 < slot["expires"] - monotonic() <= 30
    answer = await ask("Zeige Notiz 2")
    assert "Zitronenwasser" in answer and "Kakao" not in answer, answer
    assert rt.journal.data["facts"] == before
    assert "Lösche Notiz" in await ask(FORGET)
    assert rt.journal.data["facts"] == before
    reply = await ask("Lösche Notiz 1")
    keep = {key: row for key, row in before.items() if "Zitronenwasser" in row["text"]}
    assert len(keep) == 1 and rt.journal.data["facts"] == keep, reply
    assert not session(installed).pending and not calls and not request.called
    assert await h.config_entries.async_reload(entry.entry_id)
    again = dialogue(installed, "new-session")
    assert "Zitronenwasser" in await again(DRINK)
    assert entry.runtime_data.journal.data["facts"] == keep
    assert next(iter(keep.values()))["owner"] == owner.id
    assert not entry.runtime_data.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Ja",
        "2",
        "Nein",
        "Lösche Notiz 2?",
        "„Lösche Notiz 1“",
        "Lösche Notiz 3",
        "Lösche Notiz 1 nicht",
        "Lösche Notiz 1 und 2",
        "Lösche Notiz -1",
        "Zeige Notiz 1",
    ],
)
async def test_refuse_unclear_deletion(installed, line):
    rt, calls, ask, request = await two_notes(installed)
    before = deepcopy(rt.journal.data["facts"])
    await ask(FORGET)
    await ask(line)
    assert rt.journal.data["facts"] == before
    assert not calls and not request.called


@pytest.mark.parametrize("event", ["read", "expired", "revised", "disabled", "foreign", "session", "topic"])
async def test_stale_note_selection(installed, event):
    rt, calls, ask, request = await two_notes(installed)
    before = deepcopy(rt.journal.data["facts"])
    await ask(DRINK if event == "read" else FORGET)
    slot = session(installed).pending
    assert slot["type"] == "note_choice"
    if event == "expired":
        slot["expires"] = monotonic() - 1
    elif event == "revised":
        rt.journal.data["revision"] = "0" * 32
    elif event == "disabled":
        rt.settings["memory_read"] = False
    elif event == "topic":
        await ask("Guten Tag")
    if event == "foreign":
        h, entry, _ = installed
        peer = await h.auth.async_create_user("Alma", group_ids=[GROUP_ID_USER])
        for question in (DRINK, FORGET, "Lösche Notiz 2"):
            answer = (await say(h, entry, peer.id, question, "chat14"))[0]
            assert "Kakao" not in answer and "Zitronenwasser" not in answer
    else:
        await ask("Lösche Notiz 2", "another" if event == "session" else "chat14")
    assert rt.journal.data["facts"] == before
    assert not calls and not request.called


@pytest.mark.parametrize(
    "text",
    [
        "ich nicht am liebsten Brot esse",
        "ich am liebsten Brot oder Reis esse",
        "du am liebsten Tee trinkst",
        "ich am liebsten Tee trinke wenn es kalt ist",
    ],
)
def test_no_guessed_key(text):
    assert not memory.fact_key({"type": "note", "text": text})
    assert not memory.fact_key({"type": "alias", "text": "ich am liebsten Tee trinke"})


@pytest.mark.parametrize(
    "text",
    [
        "Kannst du ihn nicht pausieren?",
        "Pausiere ihn?",
        "Setz ihn wieder fort?",
        "Könnte ich ihn pausieren?",
        "Kannst du ihn löschen?",
        "Kannst du ihn pausieren und fortsetzen?",
        "Falls er läuft, kannst du ihn pausieren?",
        "„Kannst du ihn pausieren?“",
        "Kannst du ihn? Pausieren!",
        "Kannst du ihn für 3 Minuten pausieren?",
    ],
)
def test_only_direct_pause_or_resume(text):
    assert timer_transition(text, clean(text)) is None


async def test_new_named_timer_and_multiple_ids(installed):
    rt, calls, ask = await pair(installed)
    first, second = rt.db.jobs
    original = deepcopy(rt.db.jobs)
    out = await ask("Könntest du ihn bitte kurz anhalten?")
    assert rt.db.jobs[second]["status"] == "paused" and rt.db.jobs[first] == original[first], out
    left = rt.db.jobs[second]["left"]
    assert abs(left - (original[second]["due"] - time())) < 1 and rt.db.jobs[second]["due"] is None
    out = await ask("Würdest du ihn wieder weiterlaufen lassen?")
    assert (
        rt.db.jobs[second]["status"] == "active" and abs(rt.db.jobs[second]["due"] - time() - left) < 1
    ), out
    assert rt.db.jobs[first] == original[first] and list(rt.db.jobs) == [first, second]
    assert not calls and not rt.provider.calls and not rt.journal.data["receipts"]


@pytest.mark.parametrize(
    "event", ["expired", "changed", "revoked", "during_save", "new_session", "negative", "quoted"]
)
async def test_protect_bound_pause(installed, event, monkeypatch):
    rt, calls, ask = await pair(installed, ("Kräuter",))
    key = next(iter(rt.db.jobs))
    await ask("Wie viel Zeit habe ich noch?")
    sess = session(installed)
    if event == "expired":
        sess.refs["reviewed_timer"] = (monotonic() - 31, sess.refs["reviewed_timer"][1])
    elif event == "changed":
        rt.db.jobs[key]["due"] += 30
    elif event == "revoked":
        rt.settings["owner_timer"] = False
    elif event == "during_save":
        original = rt.hass.async_add_executor_job

        async def revoke(fn, *args):
            result = await original(fn, *args)
            if getattr(fn, "__name__", None) == "encode_snapshot":
                rt.settings["owner_timer"] = False
            return result

        monkeypatch.setattr(rt.hass, "async_add_executor_job", revoke)
    before = deepcopy(rt.db.jobs)
    question = {
        "negative": "Kannst du ihn bitte nicht pausieren?",
        "quoted": "„Kannst du ihn pausieren?“",
    }.get(event, "Kannst du ihn pausieren?")
    await ask(question, "other" if event == "new_session" else "chat14")
    assert rt.db.jobs == before and not rt.journal.data["receipts"] and not calls


@pytest.mark.parametrize("event", ["expired", "changed", "creation"])
async def test_keep_never_authorizes_a_new_cancellation(installed, event):
    rt, calls, ask = await pair(installed, ("Quarz",))
    key = next(iter(rt.db.jobs))
    if event != "creation":
        await ask("Wie viel Zeit habe ich noch?")
        sess = session(installed)
        stamp, token = sess.refs["reviewed_timer"]
        sess.refs["reviewed_timer"] = (stamp - 10, token)
    assert "unverändert" in await ask("Bitte nicht abbrechen")
    if event == "expired":
        assert sess.refs["reviewed_timer"][0] == stamp - 10
        sess.refs["reviewed_timer"] = (monotonic() - 31, sess.refs["reviewed_timer"][1])
    elif event == "changed":
        rt.db.jobs[key]["due"] += 15
    before = deepcopy(rt.db.jobs)
    await ask("Ich brauche ihn nicht mehr, lösche ihn bitte")
    assert rt.db.jobs == before and not rt.journal.data["receipts"]
    assert not calls and not rt.provider.calls


async def test_mixed_dialogue_across_the_window(installed, monkeypatch):
    rt, _, calls, ask = await lamp(installed)
    rt.settings.update(research_enabled=True)
    request = server(
        rt,
        selection({"intent": "general", "operation": "explain", "negation_scope": "none"}),
        payload("Das Licht wird gestreut."),
    )
    public = []

    async def lookup(term, lang):
        public.append((term, lang))
        return ("Title", "Eine vollständige Beschreibung.", 302)

    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    for _ in range(19):
        await ask("Hallo")
    await ask("Merke dir, dass ich am liebsten Birnensaft trinke")
    sess = session(installed)
    assert sess.sequence == 20 and sess.pending["type"] == "remember" and not rt.journal.data["facts"]
    await ask("Ja")
    assert len(rt.journal.data["facts"]) == 1
    assert "Birnensaft" in await ask(DRINK)
    assert not request.called
    assert "gestreut" in await ask("Mich interessiert die Streuung von Sonnenstrahlen")
    assert request.await_count == 2 and "Birnensaft" not in repr(request.call_args_list)
    await ask("Recherchiere Ada Lovelace")
    assert "Wikipedia" in await ask("Ja") and not public
    assert "curid=302" in await ask("Ja") and len(public) == 1
    assert "Birnensaft" not in repr(public)
    for _ in range(20):
        await ask("Hallo")
    assert "Birnensaft" in await ask(DRINK)
    assert sess.sequence == 47 and [pair.sequence for pair in sess.window] == list(range(28, 48))
    assert sess.usage() <= 65536 and not sess.pending
    assert request.await_count == 2 and len(public) == 1 and not calls
    assert "Birnensaft" not in repr(rt.traces)


async def test_long_term_survives_eviction(installed):
    rt, _, calls, ask = await lamp(installed)
    await remember(ask, rt, "mein Lieblingsberg der Feldberg ist")
    before = deepcopy(rt.journal.data["facts"])
    for n in range(35):
        await ask("Hallo", f"other-{n}")
    assert (installed[2].id, "assist:text", "chat14") not in rt.dialogs.sessions
    assert "Feldberg" in await ask("Welchen Berg mag ich am liebsten?")
    assert rt.journal.data["facts"] == before and not calls and not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Vergiss bitte, was trinke ich am liebsten",
        "Vergiss bitte, was ich am liebsten trinke?",
        "Vergiss nicht, was ich am liebsten trinke",
        "Vergiss, was ich am liebsten trinke und was ich am liebsten esse",
        "Vergiss „was ich am liebsten trinke“",
        "Vergiss bitte, was ich am liebsten trinke falls ich darum bitte",
    ],
)
async def test_ambiguous_forget_does_not_remove_a_preference(installed, line):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt)
    await remember(ask, rt, "ich am liebsten Zitronentee trinke")
    before = deepcopy(rt.journal.data["facts"])
    await ask(line)
    assert rt.journal.data["facts"] == before
    assert not calls and not request.called
