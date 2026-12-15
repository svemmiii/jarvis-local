"""Creative dialogue uses an on-demand local model or a finite localized fallback."""

import re
from uuid import uuid4

from . import trace_data
from .history import CURRENT, PERSONAL, Mark, complex_question, digest, local_general_answer
from .language import frame_word
from .model import Rejected, Reply

KINDS = {
    "joke": r"witz\w*|jokes?|scherz\w*",
    "story": r"(?:kurz|gutenacht|abenteuer|fantasie)?geschichte\w*|story|stories|erzaehlung\w*|maerchen|tale|fable|fabel",
    "riddle": r"raetsel\w*|riddles?",
}
REQUEST = re.compile(
    r"^(?:verfass[e]?|dichte|schilder[e]?|ich (?:haette gern[e]?|moechte gern[e]?)|i would like|draft|invent|erzaehl\w*|erfind\w*|schreib\w*|sag|tell|give|write|compose|create|make|another|noch|ein\w*|a|lass uns)\b"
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
    r"(?: (?:with|by|in|but|and|mit|aber|und) .{1,160})?"
    r"|(?:erzaehl[e]?|schreib[e]?) (?:sie |die geschichte )?weiter .{3,160}"
)


STORY_EDIT = re.compile(
    r"(?:(?:und|and) )?(?:(?:sorg[e]? dafuer|mach[e]? es so|schreib[e]? es so|aender[e]? es so) dass? .{2,160}"
    r"|(?:in (?:der|dieser) (?:geschichte|erzaehlung|szene)|im (?:maerchen|text)) .{3,160}"
    r"|(?:und )?(?:dann|daraufhin|ploetzlich) [a-z]+ (?:sich )?(?:der|die|das|er|sie|es) .{2,140}"
    r"|(?:make sure|rewrite it so|change it so|let) (?:that )?.{2,160}"
    r"|(?:lass[e]?|gib|zeichne|beschreibe|verpasse) (?:der|die|dem|den|dieser|ihm|ihr) .{2,120}"
    r"|(?:die|der|das|the) [\w-]{2,36} (?:soll(?:te)?|sollte lieber|should|needs to) .{2,124})|"
    r"(?:und )?(?:(?:bring\w*|fueg\w*|bau\w*) .{1,130} (?:mit rein|hinein|rein|mit ein|ein|hinzu|dazu)"
    r"|(?:mach\w*|schreib\w*|erzaehl\w*|gestalte) (?:es|sie|das|die geschichte|den text) (?:etwas |noch )?(?:lustiger|kuerzer|laenger|spannender|trauriger|anders)"
    r"|(?:aender\w*|ersetz\w*|entfern\w*) (?:die |den |das )?(?:figur|hauptfigur|ende|anfang|handlung|charakter)\b.{0,100}"
    r"|(?:add|include|introduce|replace) .{1,96}|make (?:it|the story) (?:funnier|scarier|longer|shorter|more exciting))"
    r"|"
    r"(?:mach\w*|kuerz\w*|erweiter\w*|verkuerz\w*|bring\w*|fueg\w*|add|include|make|shorten)\b.{0,140}\b(?:geschichte|erzaehlung|story|kuerzer|shorter)\b(?: (?:ein|hinzu|dazu|please|bitte))?"
)


# Extra writing frames require a live story session. They never nominate a
# physical target. Bound both the grammatical prefix and the rest of the text.
REVISION = re.compile(
    r"(?:(?:und|and) )?(?:"
    r"(?:veraender[e]?|aender[e]?|bearbeite|ueberarbeite|schreib[e]?|kuerze?|verlaengere?|formuliere|gestalte|mach[e]?) "
    r"(?:(?:den|die|das|diesen|diese|dieses|einen|eine) )?(?:(?:letzte[nr]?|erste[nr]?|naechste[nr]?|bisherige[nr]?) )?"
    r"(?:schluss|ende|anfang|kapitel|absatz|handlung|geschichte|szene|dialog|figur|erzaehlung|text)\b.{0,180}"
    r"|(?:kannst du|koenntest du|wuerdest du) (?:den |die |das )?(?:letzte[nr]? |erste[nr]? )?"
    r"(?:absatz|schluss|ende|kapitel|text|geschichte|szene) .{0,110}(?:schreiben|formulieren|erzaehlen|aendern|kuerzen|erweitern|umschreiben|umschreiben lassen|machen)"
    r"|(?:im (?:naechsten|letzten|zweiten) (?:absatz|kapitel|teil)|in der (?:naechsten|letzten) szene) .{3,170}"
    r"|(?:der|die|das) (?:[\w-]{2,28} ){1,3}(?:soll|sollte|darf|muss) .{2,145}"
    r"|(?:please )?(?:rewrite|change|expand|revise|shorten|extend|edit|rework|replace|retell) (?:the |that )?"
    r"(?:(?:last|next|first|final|previous) )?(?:chapter|sentence|scene|paragraph|ending|beginning|dialogue|story|plot|protagonist)\b.{0,160}"
    r"|in the (?:next|last|second) (?:scene|chapter|paragraph) .{3,160}"
    r")"
)
# A retelling modifies the preceding story. Its subject is prose, never an
# executable command. Retain the original utterance for the local model.
RETELL = re.compile(
    r"(?:(?:erzaehle?|schreibe?) (?:dieselbe geschichte|die handlung|die erzaehlung|sie) "
    r"(?:(?:noch einmal|erneut) )?(?:aus|als|in|mit) .{2,110}"
    r"|mache? aus (?:der geschichte|der erzaehlung|dem text) (?:ein\w* )?.{2,90}"
    r"|(?:setze?|fuehre?) (?:die geschichte|die erzaehlung|sie) mit .{2,90} fort"
    r"|(?:eine )?(?:neue|andere) (?:fassung|version) (?:mit|als|aus) .{2,90}"
    r"|(?:jetzt |nun )?soll .{2,70} in (?:der geschichte|der erzaehlung|dem text) vorkommen)"
)
INVENT = re.compile(
    r"(?:denke? dir (?:eine )?(?:(?:kurze|spannende|lustige) )?(\w+) (?:ueber|mit|von) .{2,110} aus|"
    r"ich moechte (?:gerne? )?eine (?:(?:erfundene|kurze|neue) )?(\w+) (?:ueber|mit|von) .{2,110} hoeren)"
)
STORY_WORDS = frozenset({"geschichte", "erzaehlung", "maerchen", "kurzgeschichte", "story", "stories"})


def writing_form(text, previous):
    """Classify a bounded topic typo for routing only. The model receives the original input."""
    active = previous and previous[0] == "story"
    if len(text) <= 180 and (m := INVENT.fullmatch(text)):
        token = m[1] or m[2]
        if frame_word(token, STORY_WORDS) in STORY_WORDS:
            return "erzaehle eine geschichte " + text
    if active and text.startswith("er"):
        verb, _, tail = text.partition(" ")
        # A transposition around an umlaut swaps one letter, not the
        # two characters of its normalized spelling.
        repaired = frame_word(verb.replace("ae", "ä"), frozenset({"erzähle", "erzähl"}))
        text = repaired.replace("ä", "ae") + " " + tail
    if len(text) > 400 or not (REQUEST.search(text) or active):
        return text
    if not re.search(r"\b(?:gesch|erz[a-z]|maer|kurzg|sto)", text):
        return text
    from .language import distance

    tokens = text.split()
    for i, token in enumerate(tokens[:10]):
        if token in STORY_WORDS:
            break
        if not token.isalpha() or not 5 <= len(token) <= 16:
            continue
        matched = [word for word in STORY_WORDS if word[:3] == token[:3] and distance(token, word) == 1]
        if len(matched) == 1:
            tokens[i] = matched[0]
            break
    return " ".join(tokens)


def revision(text, previous):
    if not previous or previous[0] != "story" or len(text) > 260:
        return False
    if STORY_EDIT.fullmatch(text):
        return True
    if re.search(r"\b(?:nicht|kein\w*|niemals|never|not|don t)\b", text):
        return False
    return bool(REVISION.fullmatch(text) or RETELL.fullmatch(text))


def narrative(text, previous):
    """Story context takes precedence over verbs inside a requested passage."""
    form = writing_form(text, previous)
    if revision(form, previous) or CONTINUE.fullmatch(form) or explicit_request(form):
        return form
    return ""


def explicit_request(text):
    """Distinguish an authored narrative from a real-world device operation."""
    # A bare noun may be a request ("another story") or the subject of a
    # statement. Do not start a creative turn on a critique or a negation.
    if re.search(r"\b(?:nicht|nichts|kein\w*|never|not|don t|do not)\b", text):
        return False
    if re.match(r"^(?:ein\w*|a|another)\b", text) and re.search(
        r"\b(?:ist|war|sind|waren|hat|hatte|is|was|were|has|had)\b", text
    ):
        return False
    return bool(
        REQUEST.search(text)
        and any(re.search(r"\b(?:" + topic + r")\b", text) for topic in KINDS.values())
        and not re.search(r"^(?:mach\w*|make|set|turn|schalt\w*) (?:die|das|den|the) ", text)
    )


def mark_local(actor, msg, reply, count):
    turn = CURRENT.get()
    if turn and turn.user and (actor.owner or actor.personal) and not PERSONAL.search(turn.user.content):
        scope = turn.scope(actor, msg.lang)
        _, chain = turn.previous(scope) if count else ([], "")
        turn.mark = Mark(scope, digest(turn.user, reply.text), chain or uuid4().hex, creative=True)


async def respond(rt, actor, msg, sess, raw, text, previous):
    kind = next((k for k, topic in KINDS.items() if re.search(r"\b(?:" + topic + r")\b", text)), "")
    editing = revision(text, previous)
    continuation = bool(CONTINUE.fullmatch(text) or editing)
    if continuation:
        if not previous or previous[0] != "story":
            return msg.reply("story_which", ask=True)
        kind = "story"
    elif AMUSE.fullmatch(text):
        kind = "joke"
    elif kind and not explicit_request(text):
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
                previous_general=bool(count)
                and not (kind == "story" and not continuation and not MORE.fullmatch(text)),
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
    if continuation and failure == "repeated_creative":
        # A failed edit is not a new story. Bind the refusal to the same
        # authenticated pair chain, without feeding it to a later revision.
        reply = msg.reply("story_repeated")
        turn = CURRENT.get()
        if turn and turn.user and (actor.owner or actor.personal) and not PERSONAL.search(raw):
            scope = turn.scope(actor, msg.lang)
            prior, chain = turn.previous(scope, creative_only=True)
            if prior and chain:
                turn.mark = Mark(scope, digest(turn.user, reply.text), chain, creative=True, omitted=True)
                sess.kind, sess.creative = "creative", previous
        return reply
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
