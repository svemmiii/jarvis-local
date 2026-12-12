"""Native setup and option dialogs with explicit consent to everyday access."""

import math
import re

import probatio as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector as sel
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .bindings import current_wake_grants, device_options, weather_options
from .const import DEFAULTS, DOMAIN
from .messages import Messages
from .model import Rejected
from .policy import setup_info
from .profiles import member, pins, update_profile
from .provider import Provider, local_base

ADVANCED = {
    "general": {
        "diagnostic_trace",
        "trace_count",
        "history_days",
        "resource_guard",
        "context_ttl",
        "confirmation_seconds",
    },
    "model": {
        "warm_timeout",
        "cold",
        "cold_timeout",
        "cold_idle_minutes",
        "complex_model",
        "local_context_limit",
    },
    "devices": {
        "start_script",
        "stop_script",
        "stop_idle_minutes",
        "wake_devices",
        "followup_seconds",
        "reply_gain",
    },
}


class OptionSchema(vol.Schema):
    """Collapsible HA sections with the same validated flat storage and 0.2.0 API."""

    def __init__(self, step, fields):
        self.technical = ADVANCED[step]
        hidden = {k: v for k, v in fields.items() if k.schema in self.technical}
        shown = {k: v for k, v in fields.items() if k.schema not in self.technical}
        shown[vol.Optional("advanced", default=dict)] = section(vol.Schema(hidden), {"collapsed": True})
        super().__init__(shown)

    def __call__(self, data, **kwargs):
        if isinstance(data, dict) and "advanced" not in data:
            data = dict(data)
            data["advanced"] = {k: data.pop(k) for k in self.technical if k in data}
        result = super().__call__(data, **kwargs)
        result.update(result.pop("advanced"))
        return result


def select(options):
    return sel.SelectSelector(
        sel.SelectSelectorConfig(options=options, mode=sel.SelectSelectorMode.DROPDOWN)
    )


def field(defaults, key, validator):
    return {vol.Optional(key, default=defaults[key]): validator}


def slider():
    return sel.NumberSelector(
        sel.NumberSelectorConfig(min=0, max=100, step=5, mode=sel.NumberSelectorMode.SLIDER)
    )


class WholeNumber(sel.NumberSelector):
    """Use HA's numeric input while rejecting silently rounded or boolean values."""

    def __call__(self, value):
        if isinstance(value, bool):
            raise vol.Invalid("Expected a whole number")
        number = super().__call__(value)
        if not number.is_integer():
            raise vol.Invalid("Expected a whole number")
        return int(number)


def num(lo, hi):
    return WholeNumber(sel.NumberSelectorConfig(min=lo, max=hi, step=1, mode=sel.NumberSelectorMode.BOX))


PASSWORD = sel.TextSelector(sel.TextSelectorConfig(type=sel.TextSelectorType.PASSWORD))
SHORT = vol.All(str, vol.Length(max=160))
URL = vol.All(str, vol.Length(max=512))


class FridayFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self):
        self.initial = {}
        self.models = []

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            owner = await self.hass.auth.async_get_owner()
            if owner is None:
                return self.async_abort(reason="owner_missing")
            self.initial = {
                **user_input,
                "owner": owner.id,
                "policy_version": 2,
                "adopt_existing": bool(user_input.get("everyday")),
            }
            if user_input.get("use_model"):
                return await self.async_step_provider()
            return await self.finish()
        account = setup_info()
        return self.async_show_form(
            step_id="user",
            description_placeholders={"account": account or "Home Assistant"},
            data_schema=vol.Schema(
                {
                    vol.Required("name", default="FRIDAY Local"): vol.All(str, vol.Length(min=1, max=80)),
                    vol.Required("language", default="auto"): select(["auto", "de", "en"]),
                    vol.Optional("everyday", default=bool(account)): bool,
                    vol.Optional("use_model", default=False): bool,
                }
            ),
        )

    async def finish(self):
        if self.initial.get("everyday"):
            return await self.async_step_access()
        return self.complete_setup()

    async def async_step_access(self, user_input=None):
        from .catalog import Catalog
        from .policy import eligible

        catalog = Catalog(self.hass, self.hass.async_create_task)
        await catalog.rebuild()
        registry = er.async_get(self.hass)
        preview = {
            eid: (item.identity, grant.level, item.exposed)
            for eid, item in catalog.items.items()
            if (grant := eligible(item, False, True, registry.async_get(eid)))
        }
        if user_input is not None and preview == self._shown:
            if not user_input["approve"]:
                self.initial.update(everyday=False, adopt_existing=False)
            return self.complete_setup()
        self._shown = preview
        return self.async_show_form(
            step_id="access",
            description_placeholders={
                "read": str(len(preview)),
                "control": str(sum(row[1] == 2 for row in preview.values())),
                "excluded": str(len(catalog.items) - len(preview)),
            },
            data_schema=vol.Schema({vol.Required("approve", default=False): bool}),
            errors={"base": "preview_changed"} if user_input is not None else {},
        )

    def complete_setup(self):
        data = {k: v for k, v in self.initial.items() if k not in {"use_model", "name"}}
        return self.async_create_entry(title=self.initial["name"], data=data)

    async def async_step_provider(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                base = local_base(user_input["local_url"])
                self.initial.update(user_input, local_url=base)
                if not user_input.get("manual_model"):
                    self.models = await Provider(lambda: async_get_clientsession(self.hass)).models(
                        base, user_input.get("local_token", "")
                    )
                return await self.async_step_model()
            except Rejected as err:
                errors["base"] = err.key
        return self.async_show_form(
            step_id="provider",
            data_schema=vol.Schema(
                {
                    vol.Required("local_url"): URL,
                    vol.Optional("local_token", default=""): PASSWORD,
                    vol.Optional("manual_model", default=False): bool,
                }
            ),
            errors=errors,
        )

    async def async_step_model(self, user_input=None):
        manual = not self.models
        errors = {}
        if user_input is not None:
            self.initial["local_model"] = user_input["local_model"]
            if manual and not user_input.get("test_local"):
                errors["test_local"] = "test_required"
            elif manual:
                try:
                    settings = {**DEFAULTS, **self.initial}
                    await Provider(lambda: async_get_clientsession(self.hass)).answer(
                        settings, "What is two plus two?", "en"
                    )
                except Rejected as err:
                    errors["base"] = err.key
            if not errors:
                self.initial.pop("manual_model", None)
                return await self.finish()
        schema = {
            vol.Required(
                "local_model", default=self.models[0] if len(self.models) == 1 else vol.UNDEFINED
            ): select(self.models) if self.models else vol.All(str, vol.Length(min=1, max=160))
        }
        if manual:
            schema[vol.Required("test_local", default=False)] = bool
        return self.async_show_form(step_id="model", data_schema=vol.Schema(schema), errors=errors)

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            return self.async_update_reload_and_abort(entry, title=user_input["name"])
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema(
                {vol.Required("name", default=entry.title): vol.All(str, vol.Length(min=1, max=80))}
            ),
        )

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        entry = self._get_reauth_entry()
        data = {**entry.data, **entry.options}
        errors = {}
        if user_input is not None:
            try:
                client = Provider(lambda: async_get_clientsession(self.hass))
                await client.models(data["local_url"], user_input["local_token"])
                return self.async_update_reload_and_abort(entry, options={**entry.options, **user_input})
            except Rejected as err:
                errors["base"] = err.key
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required("local_token"): PASSWORD}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Options()


class Options(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        return self.async_show_menu(
            step_id="init", menu_options=["general", "profiles", "devices", "weather", "model", "paid"]
        )

    @property
    def current(self):
        return {**DEFAULTS, **self.config_entry.data, **self.config_entry.options}

    def save(self, data):
        options = {**self.config_entry.options, **data}
        options["wake_grants"] = current_wake_grants({**self.current, **options})
        return self.async_create_entry(data=options)

    async def async_step_general(self, user_input=None):
        d = {**self.current, **getattr(self, "_style_draft", {})}
        if user_input is not None:
            data = dict(user_input)
            if data.pop("preview", False):
                self._style_draft = data
                return await self.async_step_general_preview()
            return self.save(data)
        schema = {}
        for key, validator in {
            "language": select(["auto", "de", "en"]),
            "formal": bool,
            "honorific": vol.All(str, vol.Length(max=30)),
            "profile_name": vol.All(str, vol.Length(max=30)),
            "diagnostic_trace": bool,
            "trace_count": num(16, 128),
            "history_days": num(1, 30),
            "resource_guard": bool,
            "humor": slider(),
            "length": slider(),
            "formality": slider(),
            "initiative": slider(),
            "context_ttl": num(30, 600),
            "confirmation_seconds": num(1, 10),
        }.items():
            schema.update(field(d, key, validator))
        schema[vol.Optional("preview", default=False)] = bool
        return self.async_show_form(step_id="general", data_schema=OptionSchema("general", schema))

    async def async_step_general_preview(self, user_input=None):
        from .personality import style_preview

        if user_input is not None:
            if user_input.get("apply"):
                return self.save(self._style_draft)
            return await self.async_step_general()
        settings = {**self.current, **self._style_draft}
        language = settings["language"]
        if language == "auto":
            language = self.hass.config.language.split("-")[0]
        if language not in {"de", "en"}:
            language = "de"
        rt = self.config_entry.runtime_data
        # The configured language may itself be part of the uncommitted draft.
        msg = Messages(language, rt.tables[language], settings)
        return self.async_show_form(
            step_id="general_preview",
            description_placeholders={"sample": style_preview(msg, settings)},
            data_schema=vol.Schema({vol.Required("apply", default=True): bool}),
        )

    async def async_step_profiles(self, user_input=None):
        d = self.current
        errors = {}
        accounts = await self.hass.auth.async_get_users()
        personal_ids = {u.id for u in accounts if u.is_active and not u.system_generated and not u.is_owner}
        if user_input is not None:
            for key in ("quiet_start", "quiet_end"):
                if user_input[key] and not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", user_input[key]):
                    errors[key] = "clock"
            if bool(user_input["quiet_start"]) != bool(user_input["quiet_end"]):
                errors["quiet_end"] = "clock"
            readers = set(user_input.get("profile_readers", d["profile_readers"]))
            controls = set(user_input.get("profile_controllers", d["profile_controllers"]))
            if (
                not controls <= readers <= personal_ids
                or len(readers) > 16
                or user_input.get("guest_user") in readers
            ):
                errors["profile_readers"] = "profiles_invalid"
            sid = user_input.get("satellite", "")
            user_input["satellite_identity"] = ""
            user_input["satellite_device_id"] = ""
            if sid:
                item = self.config_entry.runtime_data.catalog.live(sid)
                reg_entry = er.async_get(self.hass).async_get(sid)
                if (
                    not item
                    or item.excluded
                    or item.domain != "assist_satellite"
                    or not reg_entry
                    or not reg_entry.device_id
                ):
                    errors["satellite"] = "bound_device"
                else:
                    user_input["satellite_identity"] = item.identity
                    user_input["satellite_device_id"] = reg_entry.device_id
            if user_input.get("shared_timers") and (not sid or not user_input.get("guest_user")):
                errors["shared_timers"] = "bound_guest"
            if user_input.get("voice_delivery") and not sid:
                errors["voice_delivery"] = "bound_device"
            if user_input.get("private_voice") and not user_input.get("voice_delivery"):
                errors["private_voice"] = "enable_voice"
            if user_input.get("quiet_timer_level", 0) not in {0, 5, 10, 15, 20}:
                errors["quiet_timer_level"] = "enable_quiet_player"
            else:
                user_input["quiet_timer_level"] = int(user_input.get("quiet_timer_level", 0))
            player = user_input.get("quiet_player", "")
            user_input["quiet_player_identity"] = ""
            if player:
                item = self.config_entry.runtime_data.catalog.live(player)
                reg_entry = er.async_get(self.hass).async_get(player)
                if (
                    not sid
                    or not item
                    or item.excluded
                    or item.domain != "media_player"
                    or not reg_entry
                    or not reg_entry.device_id
                    or reg_entry.device_id != user_input["satellite_device_id"]
                ):
                    errors["quiet_player"] = "player_binding"
                else:
                    user_input["quiet_player_identity"] = item.identity
            if user_input.get("quiet_timer_level", 0) and (
                not player or not user_input.get("voice_delivery")
            ):
                errors["quiet_timer_level"] = "enable_quiet_player"
            if not errors:
                profiles = dict(d["profiles"])
                for uid in set(d["profile_readers"]) - readers:
                    profiles[uid] = {"revoked": True}
                if profiles.get(user_input["guest_user"], {}).get("jobs_only"):
                    errors["guest_user"] = "profiles_invalid"
                else:
                    try:
                        for key in ("owner_phones", "owner_tablets"):
                            user_input[key] = pins(self.config_entry.runtime_data, user_input[key], d[key])
                        self._account = user_input.pop("edit_profile")
                        self._draft = {**user_input, "profiles": profiles}
                        if self._account:
                            return await self.async_step_account()
                        return self.save(self._draft)
                    except Rejected as err:
                        errors["base"] = err.key
        users = [
            {"value": u.id, "label": u.name or u.id}
            for u in accounts
            if u.is_active and not u.is_admin and not u.system_generated
        ]
        personal_users = [
            {"value": u.id, "label": u.name or u.id} for u in accounts if u.id in personal_ids
        ]
        personal_picker = sel.SelectSelector(
            sel.SelectSelectorConfig(options=personal_users, multiple=True)
        )
        none = {"value": "", "label": "—"}
        targets = [
            none,
            *[
                {"value": k, "label": k}
                for k in sorted(self.hass.services.async_services().get("notify", {}))
                if k.startswith("mobile_app_")
            ],
        ]
        sats = [
            none,
            *[
                {"value": eid, "label": eid}
                for eid in self.hass.states.async_entity_ids("assist_satellite")
            ],
        ]
        schema = {vol.Optional("edit_profile", default=""): select([none, *personal_users])}
        for key in ("owner_phones", "owner_tablets"):
            schema[vol.Optional(key, default=[p["entity"] for p in d[key]])] = self.batteries()
        for key, validator in {
            "guest_user": select([none, *users]),
            "profile_readers": personal_picker,
            "profile_controllers": personal_picker,
            "satellite": select(sats),
            "private_notify": select(targets),
            "jobs": bool,
            "owner_timer": bool,
            "owner_reminder": bool,
            "quiet_player": select(
                [
                    none,
                    *[{"value": e, "label": e} for e in self.hass.states.async_entity_ids("media_player")],
                ]
            ),
            "quiet_timer_level": sel.NumberSelector(
                sel.NumberSelectorConfig(min=0, max=20, step=5, mode=sel.NumberSelectorMode.SLIDER)
            ),
            "shared_timers": bool,
            "voice_delivery": bool,
            "private_voice": bool,
            "todo_write": bool,
            "presence_enabled": bool,
            "quiet_start": str,
            "quiet_end": str,
        }.items():
            schema.update(field(d, key, validator))
        return self.async_show_form(step_id="profiles", data_schema=vol.Schema(schema), errors=errors)

    @staticmethod
    def batteries():
        return sel.EntitySelector(sel.EntitySelectorConfig(domain="sensor", multiple=True))

    async def async_step_account(self, user_input=None):
        uid = self._account
        account = await self.hass.auth.async_get_user(uid)
        d = self._draft
        if (
            not account
            or not account.is_active
            or account.system_generated
            or account.is_owner
            or uid == d["guest_user"]
        ):
            return self.async_abort(reason="account_unavailable")
        errors = {}
        if user_input is not None:
            try:
                return self.save(update_profile(self.config_entry.runtime_data, d, uid, user_input))
            except Rejected as err:
                errors["base"] = err.key
        pref = d["profiles"].get(uid, {})
        notify = [
            {"label": k or "—", "value": k}
            for k in [
                "",
                *sorted(
                    n
                    for n in self.hass.services.async_services().get("notify", {})
                    if n.startswith("mobile_app_")
                ),
            ]
        ]
        schema = {}
        for key, default, validator in (
            ("enabled", member(d, uid), bool),
            ("profile_name", "", vol.All(str, vol.Length(max=30))),
            ("formal", self.current["formal"], bool),
            ("honorific", "", vol.All(str, vol.Length(max=30))),
            ("read", uid in d["profile_readers"], bool),
            ("control", uid in d["profile_controllers"], bool),
            ("timer", False, bool),
            ("reminder", False, bool),
            ("private_notify", "", select(notify)),
        ):
            schema[vol.Optional(key, default=pref.get(key, default))] = validator
        for key in ("phones", "tablets"):
            schema[vol.Optional(key, default=[p["entity"] for p in pref.get(key, ())])] = self.batteries()
        return self.async_show_form(
            step_id="account",
            data_schema=vol.Schema(schema),
            errors=errors,
            description_placeholders={"account": account.name or account.id},
        )

    async def async_step_model(self, user_input=None):
        d = self.current
        errors = {}
        if user_input is not None:
            try:
                if user_input["cold"] and user_input["cold_timeout"] < user_input["warm_timeout"]:
                    raise Rejected("budget_order")
                clear = user_input.pop("clear_token")
                if clear:
                    user_input["local_token"] = ""
                elif not user_input["local_token"]:
                    user_input["local_token"] = d["local_token"]
                if user_input["local_url"]:
                    base = local_base(user_input["local_url"])
                    if not user_input["local_model"]:
                        raise Rejected("model_missing")
                    if (
                        d["local_token"]
                        and base != d["local_url"]
                        and user_input["local_token"] == d["local_token"]
                    ):
                        raise Rejected("token_target")
                    user_input["local_url"] = base
                    if user_input.pop("test", False):
                        models = await Provider(lambda: async_get_clientsession(self.hass)).models(
                            base, user_input["local_token"]
                        )
                        if user_input["local_model"] not in models:
                            raise Rejected("model_missing")
                return self.save({k: v for k, v in user_input.items() if k != "test"})
            except Rejected as err:
                errors["base"] = err.key
        return self.async_show_form(
            step_id="model",
            data_schema=OptionSchema(
                "model",
                {
                    **field(d, "local_url", URL),
                    **field(d, "local_model", SHORT),
                    vol.Optional("local_token", default=""): PASSWORD,
                    vol.Optional("clear_token", default=False): bool,
                    **field(d, "warm_timeout", num(15, 120)),
                    **field(d, "auto_model", bool),
                    **field(d, "cold", bool),
                    **field(d, "cold_timeout", num(15, 180)),
                    **field(d, "cold_idle_minutes", num(1, 120)),
                    **field(d, "complex_model", SHORT),
                    **field(d, "local_context_limit", num(512, 131072)),
                    vol.Optional("test", default=False): bool,
                },
            ),
            errors=errors,
        )

    def entities(self, domain):
        return sorted(self.hass.states.async_entity_ids(domain))

    def optional_entity(self, domain):
        return select([{"value": eid, "label": eid or "—"} for eid in ["", *self.entities(domain)]])

    async def async_step_devices(self, user_input=None):
        d = self.current
        errors = {}
        if user_input is not None:
            try:
                return self.save(device_options(self.config_entry.runtime_data, user_input))
            except Rejected as err:
                errors["base"] = err.key
        schema = {}
        for key, domain, refs in (
            ("extra_satellites", "assist_satellite", d["extra_satellite_pins"]),
            ("extra_players", "media_player", d["extra_player_pins"]),
        ):
            schema[vol.Optional(key, default=[v["entity"] for v in refs.values()])] = sel.SelectSelector(
                sel.SelectSelectorConfig(options=self.entities(domain), multiple=True)
            )
        schema[vol.Optional("wake_devices", default=sorted(current_wake_grants(d)))] = sel.SelectSelector(
            sel.SelectSelectorConfig(options=self.entities("assist_satellite"), multiple=True)
        )
        for key in ("room_timers", "voice_followup", "handoff"):
            schema.update(field(d, key, bool))
        schema.update(field(d, "followup_seconds", num(5, 20)))
        schema.update(field(d, "reply_gain", num(1, 20)))
        schema[vol.Optional("source_tts", default=d["quiet_tts"].get("entity", ""))] = self.optional_entity(
            "tts"
        )
        schema[vol.Optional("start_script", default=d["wake_script"].get("entity", ""))] = (
            self.optional_entity("script")
        )
        schema[vol.Optional("stop_script", default=d["stop_script"].get("entity", ""))] = (
            self.optional_entity("script")
        )
        schema.update(field(d, "stop_idle_minutes", num(0, 1440)))
        return self.async_show_form(
            step_id="devices", data_schema=OptionSchema("devices", schema), errors=errors
        )

    async def async_step_weather(self, user_input=None):
        d = self.current
        errors = {}
        if user_input is not None:
            try:
                return self.save(weather_options(self.config_entry.runtime_data, user_input))
            except Rejected as err:
                errors["base"] = err.key
        schema = {
            vol.Optional("zone", default="zone.home"): select(
                sorted({"zone.home", *self.entities("zone"), *d["weather_locations"]})
            ),
            vol.Optional(
                "source_weather",
                default=d["weather_locations"].get("zone.home", {}).get("weather", {}).get("entity", ""),
            ): self.optional_entity("weather"),
            vol.Optional(
                "gps_tracker", default=d["location_tracker"].get("entity", "")
            ): self.optional_entity("device_tracker"),
        }
        pairs = (
            ", ".join(f"{key} → {row['weather']['entity']}" for key, row in d["weather_locations"].items())
            or "—"
        )
        return self.async_show_form(
            step_id="weather",
            data_schema=vol.Schema(schema),
            errors=errors,
            description_placeholders={"sources": pairs},
        )

    async def async_step_paid(self, user_input=None):
        d = self.current
        errors = {}
        if user_input is not None:
            user_input["paid_token"] = (
                "" if user_input.pop("clear_token") else user_input["paid_token"] or d["paid_token"]
            )
            if user_input["paid_model"] and (
                not user_input["paid_token"]
                or any(
                    not math.isfinite(user_input[k]) or user_input[k] <= 0
                    for k in ("paid_input_price", "paid_output_price", "paid_budget")
                )
            ):
                errors["base"] = "paid_disabled"
            else:
                return self.save(user_input)
        price = vol.All(vol.Coerce(float), vol.Range(min=0, max=10000))
        return self.async_show_form(
            step_id="paid",
            data_schema=vol.Schema(
                {
                    vol.Optional("clear_token", default=False): bool,
                    **field(d, "paid_model", SHORT),
                    vol.Optional("paid_token", default=""): PASSWORD,
                    **field(d, "paid_input_price", price),
                    **field(d, "paid_output_price", price),
                    **field(d, "paid_budget", price),
                }
            ),
            errors=errors,
        )
