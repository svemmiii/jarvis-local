"""Follow-up to 022-a. Keep the one-turn evaluation and the homes unchanged."""

import json
from time import time
from unittest.mock import AsyncMock

import pytest
from corpus_022 import frozen, home
from language_022 import setup, stored
from test_v014 import bind
from test_v021_homes import converse
from test_v022_delivery import expire

from custom_components.friday_local import encyclopedia

SOURCE = next(row for row in frozen() if row["id"] == "A249")


@pytest.mark.parametrize("index", range(6))
@pytest.mark.parametrize("reload_while_pending", [True, False])
async def test_reminder_across_entry_reload(installed, monkeypatch, index, reload_while_pending):
    h, entry, owner = installed
    await setup(installed, index)
    rt = entry.runtime_data
    lang = rt.settings["language"]
    german = lang == "de"
    names = home(index)
    expected_service = "mobile_app_" + names["F"].lower()
    assert SOURCE["home"] == 2 and SOURCE["expect"] == "rem:1320:wäsche"
    assert rt.settings["private_notify"] == expected_service
    options = {
        k: rt.settings[k]
        for k in ("language", "jobs", "everyday", "adopt_existing", "private_notify", "diagnostic_trace")
    }
    h.config_entries.async_update_entry(entry, options={**entry.options, **options})
    sent, calls = [], []
    bind(h, "light", "turn_on turn_off toggle", calls)
    bind(h, "media_player", "volume_up volume_down volume_set", calls)
    lookup = AsyncMock(side_effect=AssertionError("unexpected external lookup"))
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    model = AsyncMock(side_effect=AssertionError("no model for reminders"))
    rt.provider.request = model

    async def transport(call):
        sent.append((call.service, call.context.user_id, dict(call.data)))

    for code in ("F", "T", "P"):
        h.services.async_register("notify", "mobile_app_" + names[code].lower(), transport)

    async def speak(line):
        return await converse(h, entry, owner, lang, line, "probe-reminder")

    request = SOURCE["utterance"] if german else "Remind me in 22 minnutes to do the Laundry"
    body = "die Wäsche" if german else "do the Laundry"
    answer = "Minuten" if german else "Minutes"
    original = stored(rt)
    for abort in (True, False):
        prompt = await speak(request)
        assert body not in prompt and stored(rt) == original and not sent
        assert rt.traces[-1][1]["pending_slot"] == "unit", prompt
        await speak("Ja" if german else "Yes")
        assert rt.traces[-1][1]["pending_slot"] == "unit"
        assert stored(rt) == original and not sent
        if abort:
            await speak("Abbrechen" if german else "Cancel")
            await speak(answer)
            assert stored(rt) == original and not sent and rt.traces[-1][1]["pending_slot"] != "unit"
    if not reload_while_pending:
        start = time()
        await speak(answer)
        ((key, job),) = rt.db.jobs.items()
        assert job["owner"] == owner.id and job["kind"] == "reminder" and job["name"] == body
        assert start + 1320 <= job["due"] <= time() + 1320 and not sent
    assert body not in json.dumps(rt.report(), ensure_ascii=False)
    assert await h.config_entries.async_reload(entry.entry_id)
    await h.async_block_till_done()
    current = entry.runtime_data
    current.provider.request = model
    assert current is not rt and rt.closed and not rt.dialogs.sessions
    assert not sent
    await speak(answer)
    if reload_while_pending:
        assert stored(current) == original
    else:
        assert current.db.jobs == {key: job}
    await expire(current)
    if reload_while_pending:
        assert not current.db.jobs and not sent
    else:
        assert len(sent) == 1 and sent[0][:2] == (expected_service, owner.id)
        assert sent[0][2]["data"]["tag"] == "friday-" + key and body in sent[0][2]["message"]
        assert current.db.jobs[key]["status"] == "submitted"
        assert await h.config_entries.async_reload(entry.entry_id)
        await h.async_block_till_done()
        current = entry.runtime_data
        await expire(current)
        assert len(sent) == 1 and current.db.jobs[key]["status"] == "submitted"
    assert body not in json.dumps(current.report(), ensure_ascii=False)
    assert not calls and not current.planner.tasks
    lookup.assert_not_awaited()
    model.assert_not_awaited()
    print(
        "REMINDER10 "
        + json.dumps(
            dict(
                home=index,
                language=lang,
                pending=reload_while_pending,
                aborted_once=True,
                scheduled_seconds=0 if reload_while_pending else 1320,
                notifications=len(sent),
                dispatch=len(calls),
                web=lookup.await_count,
                model=model.await_count,
            )
        )
    )
