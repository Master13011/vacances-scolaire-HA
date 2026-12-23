"""Tests of the day sensors when the holidays start or end (today / tomorrow).

Like every sensor of the integration, "Aujourd'hui" and "Demain" move to the next
day at 23:30:05, local time of the location. The dates are those the API sends:
midnight in Paris, i.e. 23:00 UTC the evening before (winter time). The holidays
run from 8 to 14 November included; 15 November is the return to school.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from freezegun import freeze_time

from custom_components.vacances_scolaires.sensor import (
    VacancesScolairesAujourdHuiSensor,
    VacancesScolairesDemainSensor,
)

from .common import make_entry

DATA = {
    "state": "Zone C - Holidays",
    "start_date": "07 novembre 2026 à 23:00:00 UTC",
    "end_date": "14 novembre 2026 à 23:00:00 UTC",
    "description": "Vacances de la Toussaint",
    "location": "Paris",
    "zone": "Zone C",
    "annee_scolaire": "2026-2027",
    "on_vacation": True,
}

HOLIDAYS = "En vacances"
WORK = "Pas en vacances"


def _coordinator(data=DATA) -> MagicMock:
    coordinator = MagicMock()
    coordinator.config_entry = make_entry()
    coordinator.data = data
    return coordinator


def _today(coordinator=None) -> VacancesScolairesAujourdHuiSensor:
    return VacancesScolairesAujourdHuiSensor(coordinator or _coordinator())


def _tomorrow(coordinator=None) -> VacancesScolairesDemainSensor:
    return VacancesScolairesDemainSensor(coordinator or _coordinator())


def paris(moment: str) -> str:
    """Return an instant given in Paris winter time."""
    return f"{moment}+01:00"


@pytest.mark.parametrize(
    ("now", "today", "tomorrow"),
    [
        ("2026-11-06 23:30:04", WORK, WORK),
        ("2026-11-06 23:30:05", WORK, HOLIDAYS),  # the 7th counts as today
        ("2026-11-07 12:00:00", WORK, HOLIDAYS),
        ("2026-11-07 23:30:04", WORK, HOLIDAYS),
        ("2026-11-07 23:30:05", HOLIDAYS, HOLIDAYS),  # the 8th counts as today
        ("2026-11-11 12:00:00", HOLIDAYS, HOLIDAYS),
        ("2026-11-13 23:30:04", HOLIDAYS, HOLIDAYS),
        ("2026-11-13 23:30:05", HOLIDAYS, WORK),  # the 15th is a school day
        ("2026-11-14 23:30:04", HOLIDAYS, WORK),
        ("2026-11-14 23:30:05", WORK, WORK),  # return to school
        ("2026-11-15 12:00:00", WORK, WORK),
    ],
)
def test_day_sensors_switch_at_2330(now, today, tomorrow):
    coordinator = _coordinator()
    with freeze_time(paris(now)):
        assert _today(coordinator).native_value == today
        assert _tomorrow(coordinator).native_value == tomorrow


@pytest.mark.parametrize("data", [None, {**DATA, "start_date": "?"}])
def test_day_sensors_unknown_without_dates(data):
    coordinator = _coordinator(data)
    assert _today(coordinator).native_value is None
    assert _tomorrow(coordinator).native_value is None


def test_day_sensors_use_the_next_holidays_once_the_coordinator_refreshes():
    """When the coordinator switches to the next holidays, both sensors follow."""
    coordinator = _coordinator()
    today, tomorrow = _today(coordinator), _tomorrow(coordinator)

    with freeze_time(paris("2026-12-18 12:00:00")):
        assert today.native_value == WORK
        assert tomorrow.native_value == WORK

        # Christmas holidays start tomorrow (19 December)
        coordinator.data = {
            **DATA,
            "start_date": "18 décembre 2026 à 23:00:00 UTC",
            "end_date": "03 janvier 2027 à 23:00:00 UTC",
        }
        assert today.native_value == WORK
        assert tomorrow.native_value == HOLIDAYS
