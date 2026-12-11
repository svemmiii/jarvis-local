"""Separate current readings, dated forecasts and authorized location coverage."""

from datetime import datetime, timedelta, timezone
from time import time
from zoneinfo import ZoneInfo

from homeassistant.core import SupportsResponse
from test_household import create, grant, say
from test_options import menu

from custom_components.friday_local.bindings import pin


async def test_forecast_selection_temperature_and_local_evening(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    station = create(
        hass,
        "weather",
        "city",
        "Station",
        value="sunny",
        attrs={"temperature": 17, "temperature_unit": "°C", "supported_features": 3},
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [station])
    now = datetime.now(ZoneInfo(hass.config.time_zone))
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    calls = []

    async def forecast(call):
        mode = call.data["type"]
        calls.append(mode)
        if mode == "daily":
            return {
                station: {
                    "forecast": [
                        {
                            "datetime": (day + timedelta(days=n)).date().isoformat(),
                            "temperature": 12 + n,
                            "templow": 2 + n,
                            "condition": "cloudy",
                        }
                        for n in (0, 1)
                    ]
                }
            }
        return {
            station: {
                "forecast": [
                    {
                        "datetime": (day + timedelta(hours=h)).astimezone(timezone.utc).isoformat(),
                        "temperature": temp,
                        "condition": condition,
                        "precipitation_probability": rain,
                    }
                    for h, temp, condition, rain in [
                        (11, 28, "sunny", 0),
                        (18, 9, "cloudy", 20),
                        (21, 6, "rainy", 85),
                        (25, 1, "snowy", 95),
                    ]
                ]
            }
        }

    hass.services.async_register(
        "weather", "get_forecasts", forecast, supports_response=SupportsResponse.ONLY
    )

    async def ask(line):
        return (await say(hass, entry, user.id, line))[0]

    assert "17 °C" in await ask("Wie ist das Wetter?") and not calls
    assert "Höchstwert 12 °C" in await ask("Wie wird heute das Wetter?")
    assert "Tiefstwert 3 °C" in await ask("Wie wird das Wetter morgen?")
    evening = await ask("Regnet es heute Abend?")
    assert all(v in evening for v in ("Abend", "regnerisch", "9 °C", "6 °C", "85 Prozent"))
    assert not any(v in evening for v in ("28 °C", "95 Prozent", "verschneit"))
    assert calls == ["daily", "daily", "hourly"]
    hass.states.async_set(station, "sunny", {"temperature_unit": "°C", "supported_features": 4})

    async def halves(call):
        assert call.data["type"] == "twice_daily"
        return {
            station: {
                "forecast": [
                    {
                        "datetime": day.date().isoformat(),
                        "is_daytime": True,
                        "temperature": 13,
                        "condition": "sunny",
                    },
                    {
                        "datetime": day.date().isoformat(),
                        "is_daytime": False,
                        "temperature": 3,
                        "condition": "clear-night",
                    },
                ]
            }
        }

    hass.services.async_register(
        "weather", "get_forecasts", halves, supports_response=SupportsResponse.ONLY
    )
    assert "Tiefstwert 3 °C" in await ask("Wie wird das Wetter heute Nacht?")
    assert "keine passende Vorhersage" in await ask("Regnet es heute Abend?")


async def test_location_precedence_stale_tracker_and_revocation(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    home = create(
        hass,
        "weather",
        "home",
        "Heimstation",
        value="sunny",
        attrs={"temperature": 11, "temperature_unit": "°C"},
    )
    work = create(
        hass,
        "weather",
        "work",
        "Arbeitsstation",
        value="cloudy",
        attrs={"temperature": 3, "temperature_unit": "°C"},
    )
    zid = create(hass, "zone", "office", "Bonn", value="0")
    gps = create(
        hass,
        "device_tracker",
        "phone",
        "Telefon",
        value="Bonn",
        attrs={"source_type": "gps", "in_zones": [zid], "gps_timestamp": time()},
    )
    await rt.catalog.rebuild()
    for eid in (home, work, gps):
        await grant(rt, owner.id, [eid])
    await grant(rt, owner.id, [gps], "role", role="gps")
    hass.states.async_set("weather.missing", "unknown")
    manager = hass.config_entries.options
    flow = await menu(hass, entry, "weather")
    invalid = await manager.async_configure(
        flow, {"zone": zid, "source_weather": "weather.missing", "gps_tracker": gps}
    )
    assert invalid["errors"]["base"] == "invalid_binding"
    saved = await manager.async_configure(flow, {"zone": zid, "source_weather": work, "gps_tracker": gps})
    assert saved["type"] == "create_entry"
    await hass.async_block_till_done()
    rt = entry.runtime_data
    assert rt.settings["location_tracker"] == pin(rt, gps, "device_tracker")

    async def ask(line):
        return (await say(hass, entry, owner.id, line))[0]

    assert "Bonn" in await ask("Wie ist das Wetter an meinem aktuellen Standort?")
    assert "3 °C" in await ask("Wie ist das Wetter?")
    assert "11 °C" in await ask("Wie ist das Wetter zu Hause?")
    hass.states.async_set(gps, "Nord", {"source_type": "gps", "gps_timestamp": time()})
    reply, cid = await say(hass, entry, owner.id, "Wie ist das Wetter an meinem aktuellen Standort?")
    assert "eindeutige Wetterquelle" in reply
    assert "3 °C" in (await say(hass, entry, owner.id, "Bonn", cid))[0]
    assert "3 °C" in await ask("Wie ist das Wetter in Bonn?")
    hass.states.async_set(
        gps, "Bonn", {"source_type": "gps", "in_zones": [zid], "gps_timestamp": time() - 86400}
    )
    reply = await ask("Wie ist das Wetter an meinem aktuellen Standort?")
    assert "Zu Hause" in reply and "11 °C" in reply
    await grant(rt, owner.id, [work], "revoke")
    assert "3 °C" not in await ask("Wie ist das Wetter in Bonn?")
    assert rt.provider.calls == 0
