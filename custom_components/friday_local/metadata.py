"""Read-only interpretation of HA metadata. No state history or inferred grants."""

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from hashlib import sha256

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.sensor import DEVICE_CLASS_UNITS, SensorDeviceClass
from homeassistant.helpers import area_registry as ar

from .model import words

# Vocabulary names a concept, independent of question syntax or individual entities.
TERMS = {
    "carbon_dioxide": "co2|kohlendioxid|kohlenstoffdioxid|carbon dioxide",
    "temperature": "temperatur|temperature|warm|waermer|waermsten|kaeltesten|kuehlsten|coldest|warmest|hottest|warmer|degrees",
    "humidity": "luftfeucht|feucht|humidity|humid",
    "power": "watt|leistung|power consumption|power draw",
    "energy": "energie|energy|kwh|kilowattstund|stromverbrauch|electricity consumption",
    "voltage": "netzspannung|spannung|volt|voltage",
    "current": "stromstaerke|ampere|amp|current draw",
    "frequency": "netzfrequenz|frequenz|frequency|hertz",
    "battery": "akku|batterie|battery|ladezustand|ladestand",
    "illuminance": "beleuchtungsstaerke|helligkeit|hell|dunkel|lux|illuminance|bright|dark",
    "wind_speed": "windgeschwindigkeit|windstaerke|wind|wind speed",
    "data_rate": "datenrate|bandbreite|internetverbindung|download|upload|bandwidth|internet speed",
    "data_size": "speicher|speicherplatz|storage|disk space|memory",
    "signal_strength": "signalstaerke|wlan verbindung|wlan signal|signal strength|wi fi signal|wifi",
    "pressure": "druck|pressure",
    "atmospheric_pressure": "luftdruck|air pressure",
    "moisture": "bodenfeuchte|soil moisture",
    "water": "wasserverbrauch|water consumption",
    "absolute_humidity": "absolute feuchte|absolute luftfeuchtigkeit|absolute humidity",
    "apparent_power": "scheinleistung|apparent power",
    "reactive_power": "blindleistung|reactive power",
    "power_factor": "leistungsfaktor|power factor",
    "reactive_energy": "blindenergie|reactive energy",
    "conductivity": "leitfaehigkeit|conductivity",
    "sound_pressure": "schalldruck|lautstaerke|sound pressure",
    "energy_storage": "gespeicherte energie|stored energy",
    "gas": "gasverbrauch|gas consumption",
    "precipitation": "niederschlagsmenge|regenmenge|precipitation",
    "precipitation_intensity": "regenintensitaet|rain rate",
    "wind_direction": "windrichtung|wind direction",
    "volume_flow_rate": "durchfluss|flow rate",
    "volume": "volumen|volume",
    "carbon_monoxide": "kohlenmonoxid|carbon monoxide",
    "ozone": "ozon|ozone",
    "volatile_organic_compounds": "fluechtige organische verbindungen|tvoc",
    "smoke": "rauchmelder|smoke detector",
    "garage_door": "garagentor|garage door",
    "tamper": "sabotage|tamper",
    "vibration": "erschuetterung|vibration",
    "presence": "anwesenheit|presence",
    "distance": "distanz|entfernung|distance",
    "speed": "geschwindigkeit|speed",
    "weight": "gewicht|weight",
    "aqi": "luftqualitaetsindex|aqi|air quality index",
    "pm25": "pm2.5|pm25|feinstaub",
    "pm10": "pm10",
    "ventilation": "lueftungsempfehlung|lueften|lueftungsstatus|ventilation recommendation|ventilate|air out",
    "window": "fenster|window",
    "door": "tuer|door",
    "motion": "bewegung|motion",
    "occupancy": "belegung|belegt|occupied|occupancy",
    "connectivity": "erreichbarkeit|connectivity",
}
NUMERIC = frozenset(str(k) for k in DEVICE_CLASS_UNITS)
BINARY = frozenset(str(k) for k in BinarySensorDeviceClass)
for entity_class in (*SensorDeviceClass, *BinarySensorDeviceClass):
    key = str(entity_class)
    TERMS.setdefault(key, key.replace("_", " "))

# Respect capitalization in case-sensitive SI units (mW, MW, MB vs Mb).
UNAMBIGUOUS = {
    "°C": "temperature",
    "°F": "temperature",
    "K": "temperature",
    "W": "power",
    "kW": "power",
    "V": "voltage",
    "mV": "voltage",
    "A": "current",
    "mA": "current",
    "Hz": "frequency",
    "kHz": "frequency",
    "lx": "illuminance",
    "dBm": "signal_strength",
}
NORMAL_UNIT = {
    "temperature": "°C",
    "power": "W",
    "energy": "kWh",
    "current": "A",
    "voltage": "V",
    "frequency": "Hz",
    "wind_speed": "m/s",
    "battery": "%",
    "humidity": "%",
    "carbon_dioxide": "ppm",
    "illuminance": "lx",
}
MATCHERS = {
    k: re.compile(r"(?<!\w)(?:" + "|".join(re.escape(v) for v in terms.split("|")) + r")\w*")
    for k, terms in TERMS.items()
}
# "ph" is an entire measurement symbol. As an unrestricted prefix it also
# matches everyday terms like "phone", "Phase" and "Photosynthese".
MATCHERS["ph"] = re.compile(r"\bph(?:wert(?:e|en|s)?|level[s]?)?\b")
VARIANTS = {
    "forecast": r"vorhersage|forecast|prognose|prediction",
    "trend": (
        r"ableitung|derivative|trend|aenderungsrate|differenz|delta|difference|taupunkt|dew point|dewpoint|gefuehlt|feels like|heat index|"
        r"(?:feuchte|feuchtigkeit|temperatur|co2|luftdruck|messwert) ?(?:anstieg|abfall|aenderung|zunahme|abnahme)|"
        r"\b(?:anstieg|abfall|aenderung|zunahme|abnahme) (?:der |des |von )?(?:luft)?(?:feuchte|feuchtigkeit|temperatur|co2|druck)\b"
    ),
    "historical": r"historie|historisch|historical|yesterday|gestern|durchschnitt|average",
    "setpoint": r"sollwert|solltemperatur|setpoint|target temp|zieltemperatur|(?:eco|komfort|comfort|soll|ziel) ?temperatur|(?:soll|ziel|target) ?(?:luft)?(?:feuchte|feuchtigkeit|humidity|co2)\b|preset",
    "assessment": r"status|bewertung|assessment|rating",
}
VARIANT = {k: re.compile(v) for k, v in VARIANTS.items()}
TECHNICAL = re.compile(
    r"\b(?:nas|nand|ssd|hdd|nvme|motherboard|mainboard|controller|controllerboard|festplatte|speicherchip|disk|hard drive|server|cpu|gpu|gehaeuse|gehaeusetemperatur|chassis|prozessor|processor|thermal|chip|geraetetemperatur|device temperature|akku|batterie|battery|vorlauf|kessel|heizung|heater)\b"
)
OUTDOOR = re.compile(
    r"\b(?:aussen|draussen|outside|outdoor|balkon|balcony|(?:vor|hinter|dach|klein)?garten|garden)|(?:aussen|draussen|outdoor|balkon)\b"
)
REMOTE = {
    "wohnmobil": ("wohnmobil", "motorhome", "camper"),
    "elternhaus": ("elternhaus", "eltern", "parents home"),
    "ferienhaus": ("ferienhaus", "holiday home"),
    "buero": ("buero standort", "office site"),
}
HOME = re.compile(r"\b(?:wohnung|zuhause|zu hause|daheim|bei mir|haus|home|house|apartment)\b")


def term_roles(text):
    return [k for k, rx in MATCHERS.items() if rx.search(text)]


READ_OPENER = re.compile(
    r"^(?:wie|was|welch\w*|ist|sind|zeige?|misst|lies|how|what|which|read|show|is|are)\b"
)


def subject(text):
    if re.search(
        r"\b(?:heiss|heisser|kalt|kuehl|raumtemperatur|lufttemperatur|(?:durchschnitts?|mittel|hoechst|tiefst|maximal|minimal|spitzen)temperatur)\b",
        text,
    ):
        return "temperature"
    for compound in (
        "absolute_humidity",
        "power_factor",
        "wind_direction",
        "reactive_power",
        "reactive_energy",
        "sound_pressure",
        "energy_storage",
        "volume_flow_rate",
        "precipitation_intensity",
        "garage_door",
    ):
        if MATCHERS[compound].search(text):
            return compound
    if re.search(r"\b(?:wie (?:viel[e]? )?grad|how many degrees)\b", text):
        return "temperature"
    if re.search(r"luftqualitaet|air quality|wie (?:ist|steht) (?:es um )?die luft\b", text):
        return "air_quality"
    if re.search(r"verbrauch|verbraucht|consum|electricity|strom\b", text):
        if re.search(r"heute|gestern|today|yesterday|energie|energy|kwh|kilowattstund", text):
            return "energy"
        if re.search(r"verbraucht|verbrauch|draw|uses? the most", text):
            return "power"
    if re.search(r"wie voll|how full", text) and re.search(r"handy|phone|tablet|akku|batterie", text):
        return "battery"
    # Only the first match is used here. Inventory inference still needs all roles.
    for role, matcher in MATCHERS.items():
        if matcher.search(text):
            return role
    if READ_OPENER.match(text) and len(text) <= 160:
        return misspelled_metric(text)
    return ""


# Index by initial letter. Very short tokens, numbers and device names are never corrected.
SPELLING = {}
for metric, terms in TERMS.items():
    for term in terms.split("|"):
        if term.isalpha() and len(term) >= 6:
            SPELLING.setdefault(term[0], []).append((term, metric))


def misspelled_metric(text):
    found = set()
    for token in text.split():
        if len(token) < 6 or not token.isalpha():
            continue
        scores = []
        for term, metric in SPELLING.get(token[0], ()):
            if abs(len(term) - len(token)) <= 2:
                matcher = SequenceMatcher(None, token, term, autojunk=False)
                # quick_ratio is an upper bound, never a positive match.
                if matcher.quick_ratio() < 0.87:
                    continue
                score = matcher.ratio()
                if score >= 0.87:
                    scores.append((score, metric))
        if scores:
            best = max(v for v, _ in scores)
            found.update(m for v, m in scores if best - v < 0.035)
    return found.pop() if len(found) == 1 else ""


def alternate_site(text):
    return next(
        (site for site, names in REMOTE.items() if any(re.search(r"\b" + n + r"\b", text) for n in names)),
        "",
    )


@dataclass(frozen=True, slots=True)
class Meaning:
    role: str = ""
    form: str = "current"
    conflict: bool = False
    source: str = ""


def infer(domain, name, declared, unit, platform, state_class="", manual=""):
    if domain == "climate":
        return Meaning("temperature", "current", False, "ha")
    if domain not in {"sensor", "binary_sensor"}:
        return Meaning(manual or ("weather" if domain == "weather" else ""))
    if domain == "binary_sensor":
        if re.search(
            r"thermostat|heizkoerper|window open detected|fenster offen erkannt|fenstererkennung", name
        ):
            return Meaning(manual or declared, "assessment")
        return Meaning(
            manual or declared or next((r for r in term_roles(name) if r in BINARY), ""),
            source="ha" if declared else "name",
        )
    form = next((v for v, rx in VARIANT.items() if rx.search(name)), "current")
    if form == "current" and re.search(r"wetter|weather|meteorolog", name):
        form = "weather"
    if platform in {"derivative", "trend"}:
        form = "trend"
    if manual == "ventilation" or re.search(
        r"lueftung(?:sempfehlung|sstatus)|ventilation recommendation|lueftung.{0,14}status", name
    ):
        return Meaning(
            "ventilation", "assessment", bool(unit or declared in NUMERIC), "manual" if manual else "name"
        )
    if declared and declared not in NUMERIC:
        return Meaning(manual or declared, form, bool(manual and manual != declared), "ha")
    role = manual or declared or UNAMBIGUOUS.get(unit, "")
    if not role:
        plausible = [
            r for r in term_roles(name) if r in NUMERIC and (unit or None) in DEVICE_CLASS_UNITS.get(r, ())
        ]
        if len(plausible) == 1:
            role = plausible[0]
    if not role:
        return Meaning(form=form)
    conflict = bool(
        (declared and manual and declared != manual)
        or role in NUMERIC
        and unit
        and unit not in DEVICE_CLASS_UNITS[role]
    )
    if (
        role == "temperature"
        and MATCHERS["carbon_dioxide"].search(name)
        and not MATCHERS["temperature"].search(name)
    ):
        conflict = True
    if role == "humidity" and re.search(
        r"absolute? (?:luft)?feucht|absolute humidity|bodenfeucht|soil moisture", name
    ):
        conflict = True
    if (
        role == "temperature"
        and form == "current"
        and TECHNICAL.search(name)
        and not re.search(r"thermostat|isttemperatur", name)
    ):
        form = "equipment"
    if (
        form == "current"
        and state_class in ("total", "total_increasing")
        and role in {"temperature", "carbon_dioxide", "humidity", "illuminance", "battery"}
    ):
        conflict = True
    return Meaning(
        role,
        form,
        conflict,
        "manual" if manual else "ha" if declared else "unit" if unit in UNAMBIGUOUS else "name",
    )


def evidence(item):
    return sha256(
        repr((item.name, item.area, item.device, item.kind, item.unit, item.labels, item.platform)).encode()
    ).hexdigest()


def correction(item, grant):
    if grant and grant.identity == item.identity and grant.evidence and grant.evidence == evidence(item):
        return grant.alias, grant.room
    return "", ""


def supports_sensor_role(item, role):
    # An explicit window assignment describes an exterior opening for queries.
    # It never changes HA device classes, capabilities, or a switch permission.
    if role == "window" and item.domain == "binary_sensor" and item.kind in {"door", "opening"}:
        return True
    return (
        (item.domain == "sensor" and role in NUMERIC or item.domain == "binary_sensor" and role in BINARY)
        and (not item.kind or item.kind == role)
        and (role not in NUMERIC or not item.unit or item.unit in DEVICE_CLASS_UNITS[role])
    )


def description(item, grant=None, state=None):
    attrs = state.attributes if state is not None else {}
    declared = str(attrs.get("device_class") or item.kind)
    unit = str(attrs.get("unit_of_measurement") or item.unit)
    name = words(
        " ".join((item.name, item.entity_id.partition(".")[2], item.device, *item.labels, *item.aliases))
    )
    manual = grant.role if grant and grant.identity == item.identity else ""
    result = infer(
        item.domain, name, declared, unit, item.platform, str(attrs.get("state_class") or ""), manual
    )
    if (
        item.kind
        and declared != item.kind
        or (
            item.unit
            and unit != item.unit
            and result.role in NUMERIC
            and item.unit not in DEVICE_CLASS_UNITS[result.role]
        )
    ):
        return Meaning(result.role, result.form, True, result.source)
    return result


SITE_LABEL = re.compile(r"^(?:standort|site|building|gebaeude)\s*[:=]\s*(.+)$", re.I)


def contains(text, name):
    return bool(name and re.search(r"(?<!\w)" + re.escape(words(name)) + r"(?!\w)", text))


def known_rooms(hass):
    return {area.name: tuple(area.aliases) for area in ar.async_get(hass).async_list_areas()}


def tags(item, known, grant):
    alias, override = correction(item, grant)
    names = words(
        " ".join(
            (item.name, item.device, item.entity_id.partition(".")[2], *item.labels, *item.aliases, alias)
        )
    )
    area = override or item.area
    if not area:
        matches = [a for a, aliases in known.items() if any(contains(names, k) for k in (a, *aliases))]
        area = matches[0] if len(matches) == 1 else ""
    all_names = words(" ".join((area, item.floor, names)))
    site = next(
        (words(m[1]) for label in item.labels if (m := SITE_LABEL.match(label))), ""
    ) or alternate_site(all_names)
    return area, names, site, all_names


def display(rt, item, grant, known=None):
    alias, room = correction(item, grant)
    area = room or item.area or tags(item, known if known is not None else known_rooms(rt.hass), grant)[0]
    state = rt.hass.states.get(item.entity_id)
    info = description(item, grant, state)
    needs_review = bool(grant and grant.evidence and not (alias or room))
    return {
        "area": area,
        "inferred_role": info.role,
        "form": info.form,
        "source": info.source,
        "assignment": "conflict"
        if info.conflict or needs_review
        else "unknown"
        if not area or not info.role
        else "assigned",
        "floor": item.floor,
        "unit": str(state.attributes.get("unit_of_measurement") or item.unit) if state else item.unit,
        "custom_alias": alias,
        "custom_room": room,
        "needs_review": needs_review,
    }
