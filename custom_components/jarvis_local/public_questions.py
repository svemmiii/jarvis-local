"""Positive local check for questions eligible to leave the home after confirmation."""

import re
import unicodedata

from .model import words

# Closed vocabulary for external egress. A further topic is a code change and can
# be reviewed. Free-form questions on the user's own local model do not use this list.
TOPICS = frozenset(
    """
mount everest|zugspitze|alpen|alps|himalaya|erde|earth|mond|moon|sonne|sun|merkur|mercury|
venus|mars|jupiter|saturn|uranus|neptun|neptune|milchstrasse|milky way|universum|universe|
sonnensystem|solar system|photosynthese|photosynthesis|gravitation|gravity|lichtgeschwindigkeit|
speed of light|schallgeschwindigkeit|speed of sound|regenbogen|rainbow|licht|light|
wasser|water|eis|ice|atmosphaere|atmosphere|ozean|ocean|gezeiten|tides|ebbe und flut|
vulkanismus|vulkan|volcano|tektonik|plattentektonik|plate tectonics|magnetismus|magnetism|
elektrizitaet|electricity|elektromagnetismus|electromagnetism|wechselstrom|alternating current|
gleichstrom|direct current|ohmsche gesetz|ohmsches gesetz|ohms law|kupfer|copper|eisen|iron|
wolfram|tungsten|gold|sauerstoff|oxygen|wasserstoff|hydrogen|kohlenstoff|carbon|
periodensystem|periodic table|pythagoras|pi|relativitaetstheorie|theory of relativity|
evolution|natuerliche selektion|natural selection|dinosaurier|dinosaurs|renaissance|
industrialisierung|industrial revolution|buchdruck|printing press|dampfmaschine|steam engine
""".replace("\n", "").split("|")
)

FRAME = re.compile(
    r"(?:(?:wie (?:hoch|gross|alt|tief|weit|schnell|schwer|warm) (?:ist|sind)|"
    r"wie (?:funktioniert|entsteht)|wo (?:liegt|ist)|was (?:ist|sind)|wer entdeckte|"
    r"erklaere(?: mir)?|beschreibe|erzaehle mir (?:etwas )?ueber) "
    r"(?:(?:der|die|das|ein|eine|den) )?|"
    r"(?:how (?:high|tall|large|big|old|deep|far|fast|heavy) (?:is|are)|"
    r"what (?:is|are)|where is|who discovered|explain|describe|tell me about) (?:the )?)(.+)"
)


def eligible(raw):
    normalized = unicodedata.normalize("NFC", raw).strip().rstrip("?.!").strip()
    if not normalized or not all(ch.isalpha() or ch == " " for ch in normalized):
        return False
    s = words(normalized)
    if m := re.fullmatch(r"how (?:does|do) (?:the )?(.+) work", s):
        return m[1] in TOPICS
    m = FRAME.fullmatch(s)
    return bool(m and m[1] in TOPICS)
