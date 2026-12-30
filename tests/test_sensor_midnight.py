"""The day sensors must flip when the 23:30:05 refresh fires, not before.

``native_value`` of the "Aujourd'hui" / "Demain" sensors is computed on the fly,
so reading it with a frozen clock would pass even if the daily refresh were
removed. What the user sees is the state *written* in Home Assistant, and it is
only rewritten by the coordinator or by the scheduled UTC callback.
These tests therefore go through a real setup, fire the time change, then read
``hass.states``. The dates are those the API sends (midnight in Paris).
"""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import async_fire_time_changed

from .common import FETCH, make_entry

TODAY = "sensor.vacances_scolaires_aujourd_hui_paris"
TOMORROW = "sensor.vacances_scolaires_demain_paris"

HOLIDAYS = "En vacances"
WORK = "Pas en vacances"

RECORD = {
    "start_date": "2026-11-07T23:00:00+00:00",
    "end_date": "2026-11-14T23:00:00+00:00",
    "description": "Vacances de la Toussaint",
    "location": "Paris",
    "zones": "Zone C",
    "annee_scolaire": "2026-2027",
    "population": "-",
}


def _states(hass: HomeAssistant) -> tuple[str, str]:
    return hass.states.get(TODAY).state, hass.states.get(TOMORROW).state


async def _fire(hass: HomeAssistant, freezer, moment: str) -> None:
    """Move the clock to ``moment`` (Paris) and fire the time change."""
    freezer.move_to(f"{moment}+01:00")
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()


async def test_day_sensors_flip_when_the_daily_refresh_fires(
    hass: HomeAssistant, freezer
) -> None:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to("2026-11-06 12:00:00+01:00")
    entry = make_entry()
    entry.add_to_hass(hass)

    with patch(FETCH, return_value=[RECORD]):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert _states(hass) == (WORK, WORK)

        # 23:30 has passed but the refresh has not fired: nothing is written
        freezer.move_to("2026-11-06 23:30:05+01:00")
        assert _states(hass) == (WORK, WORK)

        await _fire(hass, freezer, "2026-11-06 23:30:05")
        assert _states(hass) == (WORK, HOLIDAYS)

        await _fire(hass, freezer, "2026-11-07 23:30:05")
        assert _states(hass) == (HOLIDAYS, HOLIDAYS)

        await _fire(hass, freezer, "2026-11-13 23:30:05")
        assert _states(hass) == (HOLIDAYS, WORK)

        await _fire(hass, freezer, "2026-11-14 23:30:05")
        assert _states(hass) == (WORK, WORK)


async def test_daily_refresh_uses_the_location_timezone(
    hass: HomeAssistant, freezer
) -> None:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to("2026-11-06 21:00:00+00:00")
    entry = make_entry(location="Guadeloupe")
    entry.add_to_hass(hass)
    record = {
        **RECORD,
        "start_date": "2026-11-07T04:00:00+00:00",
        "end_date": "2026-11-14T04:00:00+00:00",
        "location": "Guadeloupe",
        "zones": "Guadeloupe",
    }

    with patch(FETCH, return_value=[record]):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert hass.states.get("sensor.vacances_scolaires_aujourd_hui_guadeloupe").state == WORK
        assert hass.states.get("sensor.vacances_scolaires_demain_guadeloupe").state == HOLIDAYS

        # 23:30:05 in Guadeloupe is 03:30:05 UTC, not 23:30:05 in Paris.
        freezer.move_to("2026-11-07 03:30:05+00:00")
        async_fire_time_changed(hass, dt_util.utcnow())
        await hass.async_block_till_done()
        assert hass.states.get("sensor.vacances_scolaires_aujourd_hui_guadeloupe").state == HOLIDAYS
        assert hass.states.get("sensor.vacances_scolaires_demain_guadeloupe").state == HOLIDAYS
