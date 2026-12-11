"""Creative dialogue uses an on-demand local model or a finite localized fallback."""

import re

from . import trace_data
from .history import complex_question, local_general_answer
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


async def respond(rt, actor, msg, sess, raw, text, previous):
    kind = next((k for k, topic in KINDS.items() if re.search(r"\b(?:" + topic + r")\b", text)), "")
    if AMUSE.fullmatch(text):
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
    if rt.settings["local_url"]:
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
            )
            sess.kind, sess.creative = "creative", (kind, count + 1)
            return Reply(answer, ask)
        except Rejected as err:
            if err.key not in {
                "offline",
                "timeout",
                "model_missing",
                "provider_error",
                "busy",
                "model_truncated",
            }:
                raise
            trace_data.record(fallback="local_collection", provider_error=err.key)
    entries = (
        ("social_joke", "joke_second", "joke_third")
        if kind == "joke"
        else (kind + "_first", kind + "_second")
    )
    sess.kind, sess.creative = "creative", (kind, count + 1)
    return msg.reply(entries[count] if count < len(entries) else "creative_exhausted")
