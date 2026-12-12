"""Creative dialogue uses an on-demand local model or a finite localized fallback."""

import re
from uuid import uuid4

from . import trace_data
from .history import CURRENT, PERSONAL, Mark, complex_question, digest, local_general_answer
from .model import Rejected, Reply

KINDS = {
    "joke": r"witz\w*|jokes?|scherz\w*",
    "story": r"geschichte\w*|story|stories|erzaehlung\w*",
    "riddle": r"raetsel\w*|riddles?",
}
REQUEST = re.compile(
    r"^(?:erzaehl\w*|erfind\w*|schreib\w*|sag|tell|give|write|make|another|noch|ein\w*|a|lass uns)\b"
    r"|^(?:hast|kennst|kennen|have|know)\b.{0,30}\b(?:ein\w*|noch|a|another|any)\b"
    r"|^(?:kannst|koenn\w*|can you|could you)\b.*\b(?:erzaehl\w*|schreib\w*|erfind\w*|sagen|tell|write|make)\b"
)
AMUSE = re.compile(r"(?:bring mich zum lachen|make me laugh)")
MORE = re.compile(
    r"(?:und |and )?(?:(?:erzaehl\w*|sag|gib|tell|give)(?: mir| me)? )?"
    r"(?:noch (?:ein\w*|mehr)(?: davon)?|mehr davon|one more|another(?: one)?)(?: bitte| please)?"
)


CONTINUE = re.compile(
    r"(?:und |and )?(?:(?:erzaehl\w*|schreib\w*|mach\w*) (?:mir )?(?:(?:sie|es|die geschichte|die erzaehlung) )?weiter"
    r"|was ist dann passiert|wie (?:geht|ging) (?:es|die geschichte|die erzaehlung) weiter|(?:was (?:passiert|geschah) )?dann"
    r"|(?:setze?|fuehre?) (?:sie|die geschichte) fort|continue(?: the story| it)?|what happened next|then what|go on)"
)


STORY_EDIT = re.compile(
    r"(?:mach\w*|kuerz\w*|erweiter\w*|verkuerz\w*|bring\w*|fueg\w*|add|include|make|shorten)\b.{0,140}\b(?:geschichte|erzaehlung|story|kuerzer|shorter)\b(?: (?:ein|hinzu|dazu|please|bitte))?"
)


def mark_local(actor, msg, reply, count):
    turn = CURRENT.get()
    if turn and turn.user and (actor.owner or actor.personal) and not PERSONAL.search(turn.user.content):
        scope = turn.scope(actor, msg.lang)
        _, chain = turn.previous(scope) if count else ([], "")
        turn.mark = Mark(scope, digest(turn.user, reply.text), chain or uuid4().hex)


async def respond(rt, actor, msg, sess, raw, text, previous):
    kind = next((k for k, topic in KINDS.items() if re.search(r"\b(?:" + topic + r")\b", text)), "")
    editing = bool(previous and previous[0] == "story" and STORY_EDIT.fullmatch(text))
    continuation = bool(CONTINUE.fullmatch(text) or editing)
    if continuation:
        if not previous or previous[0] != "story":
            return msg.reply("story_which", ask=True)
        kind = "story"
    elif AMUSE.fullmatch(text):
        kind = "joke"
    elif kind and not REQUEST.search(text):
        return None
    if not kind:
        if not MORE.fullmatch(text):
            return None
        if not previous:
            return msg.reply("more_what", ask=True)
        kind = previous[0]
    count = previous[1] if previous and previous[0] == kind else 0
    rt.note("creative", kind)
    failure = ""
    if rt.settings["local_url"]:
        if turn := CURRENT.get():
            # Only keep the bounded collection index and topic for an outer deadline.
            turn.creative_hint = (kind, previous, count, continuation)
        question = raw if not MORE.fullmatch(text) else msg.say("creative_request_" + kind)
        try:
            answer, ask = await local_general_answer(
                rt,
                actor,
                msg,
                sess,
                question,
                previous_general=bool(count),
                creative=True,
                detailed=complex_question(raw),
                continuation=continuation,
            )
            sess.kind, sess.creative = "creative", (kind, count + 1, "model")
            return Reply(answer, ask)
        except Rejected as err:
            if err.key not in {
                "offline",
                "model_budget",
                "model_loading",
                "general_topic",
                "repeated_creative",
                "timeout",
                "model_missing",
                "provider_error",
                "busy",
                "model_truncated",
            }:
                raise
            failure = err.key
            trace_data.record(fallback="local_collection", provider_error=err.key)
    if editing:
        sess.kind, sess.creative = "creative", previous
        return msg.reply("story_edit_offline")
    return local_reply(actor, msg, sess, kind, previous, count, continuation, failure)


def local_reply(actor, msg, sess, kind, previous, count, continuation, failure):
    """Complete a creative turn synchronously, including after an exhausted HTTP budget."""
    trace_data.record(fallback="local_collection")
    if continuation:
        last = previous[2] if len(previous) > 2 else ""
        key = {
            "story_first": "harbour_next",
            "harbour_next": "harbour_end",
            "story_second": "clock_next",
            "clock_next": "clock_end",
        }.get(last)
        if not key:
            trace_data.record(fallback="continuation_unavailable")
            if failure == "timeout":
                return Reply(msg.say("timeout") + " " + msg.say("story_unavailable"))
            return msg.reply("story_unavailable")
    else:
        key = None
    entries = (
        ("social_joke", "joke_second", "joke_third")
        if kind == "joke"
        else (kind + "_first", kind + "_second")
    )
    key = key or (entries[count] if count < len(entries) else "creative_exhausted")
    sess.kind, sess.creative = "creative", (kind, count + 1, key)
    answer = msg.reply(key)
    if failure == "timeout":
        answer = Reply(msg.say("creative_timeout") + " " + answer.text)
    if key != "creative_exhausted":
        mark_local(actor, msg, answer, count)
    return answer
