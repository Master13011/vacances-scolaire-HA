"""Tests of the sensors and of the base entity (without a running Home Assistant)."""

from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock, patch
from zoneinfo import ZoneInfo

import pytest
from freezegun import freeze_time
from homeassistant.core import HomeAssistant

from custom_components.vacances_scolaires.const import ATTRIBUTION, DOMAIN
from custom_components.vacances_scolaires.entity import (
    get_entry_target,
    next_daily_refresh,
)
from custom_components.vacances_scolaires.sensor import (
    VacancesScolairesAujourdHuiSensor,
    VacancesScolairesDemainSensor,
    VacancesScolairesJoursAvantProchainesSensor,
    VacancesScolairesSensor,
    get_remaining_days,
)

from .common import make_entry, make_zone_entry
from .device_info import device_value

DATA = {
    "state": "Zone C - Holidays",
    "start_date": "08 novembre 2026 à 00:00:00 UTC",
    "end_date": "14 novembre 2026 à 22:00:00 UTC",
    "description": "Vacances de la Toussaint",
    "location": "Paris",
    "zone": "Zone C",
    "annee_scolaire": "2026-2027",
    "on_vacation": True,
}


def _coordinator(entry, data) -> MagicMock:
    coordinator = MagicMock()
    coordinator.config_entry = entry
    coordinator.data = data
    return coordinator


# --- get_entry_target --------------------------------------------------------


def test_entry_target_of_a_location_entry():
    assert get_entry_target(make_entry()) == ("location", "Paris")


def test_entry_target_of_a_zone_entry():
    assert get_entry_target(make_zone_entry("Zone B")) == ("zone", "Zone B")


def test_entry_target_defaults_to_location_when_type_is_missing():
    entry = MagicMock()
    entry.data = {"location": "Lyon"}
    assert get_entry_target(entry) == ("location", "Lyon")


def test_entry_target_is_unknown_when_the_name_is_missing():
    entry = MagicMock()
    entry.data = {"config_type": "zone"}
    assert get_entry_target(entry) == ("zone", "Unknown")


# --- identity (historical unique ids and names must not change) --------------


def test_location_sensor_unique_ids_and_names():
    coordinator = _coordinator(make_entry(), DATA)

    main = VacancesScolairesSensor(coordinator)
    today = VacancesScolairesAujourdHuiSensor(coordinator)
    tomorrow = VacancesScolairesDemainSensor(coordinator)

    assert main.unique_id == "vacances_scolaires_location_Paris"
    assert today.unique_id == "vacances_scolaires_location_Paris_today"
    assert tomorrow.unique_id == "vacances_scolaires_location_Paris_tomorrow"
    assert main.name == "Paris"
    assert today.name == "Aujourd'hui Paris"
    assert tomorrow.name == "Demain Paris"


def test_zone_sensor_unique_ids_and_names():
    coordinator = _coordinator(make_zone_entry("Zone C"), DATA)

    assert VacancesScolairesSensor(coordinator).unique_id == (
        "vacances_scolaires_zone_Zone C"
    )
    assert VacancesScolairesDemainSensor(coordinator).unique_id == (
        "vacances_scolaires_zone_Zone C_tomorrow"
    )
    assert VacancesScolairesAujourdHuiSensor(coordinator).name == "Aujourd'hui Zone C"


def test_sensors_share_the_device_and_attribution():
    entry = make_entry()
    coordinator = _coordinator(entry, DATA)

    for sensor in (
        VacancesScolairesSensor(coordinator),
        VacancesScolairesAujourdHuiSensor(coordinator),
        VacancesScolairesDemainSensor(coordinator),
    ):
        assert (DOMAIN, entry.entry_id) in device_value(
            sensor.device_info, "identifiers"
        )
        assert device_value(sensor.device_info, "name") == "Vacances Scolaires"
        assert sensor.has_entity_name is True
        assert sensor.attribution == ATTRIBUTION


# --- main sensor -------------------------------------------------------------


@freeze_time("2026-11-10 12:00:00")
def test_main_sensor_state_and_attributes():
    sensor = VacancesScolairesSensor(_coordinator(make_entry(), DATA))

    assert sensor.native_value == "Zone C - Holidays"
    assert sensor.extra_state_attributes == {
        "start_date": "08 novembre 2026 à 00:00:00 UTC",
        "end_date": "14 novembre 2026 à 22:00:00 UTC",
        "start_datetime": "2026-11-08T00:00:00+00:00",
        "end_datetime": "2026-11-14T22:00:00+00:00",
        "description": "Vacances de la Toussaint",
        "location": "Paris",
        "zone": "Zone C",
        "année_scolaire": "2026-2027",
        "en_vacances": True,
        "duration_days": 4,
    }


@pytest.mark.parametrize("data", [None, {}])
def test_sensors_without_data_are_empty(data):
    coordinator = _coordinator(make_entry(), data)

    for sensor in (
        VacancesScolairesSensor(coordinator),
        VacancesScolairesAujourdHuiSensor(coordinator),
        VacancesScolairesDemainSensor(coordinator),
    ):
        assert sensor.native_value is None
        assert sensor.extra_state_attributes == {}


# --- today / tomorrow sensors ------------------------------------------------


def test_today_and_tomorrow_during_the_holidays():
    coordinator = _coordinator(make_entry(), DATA)

    with freeze_time("2026-11-10 12:00:00"):
        assert VacancesScolairesAujourdHuiSensor(coordinator).native_value == (
            "En vacances"
        )
        assert VacancesScolairesDemainSensor(coordinator).native_value == (
            "En vacances"
        )


def test_tomorrow_is_after_the_end_of_the_holidays():
    """The 14th is the return to school: it is not a holiday."""
    coordinator = _coordinator(make_entry(), DATA)

    with freeze_time("2026-11-13 12:00:00"):
        assert VacancesScolairesAujourdHuiSensor(coordinator).native_value == (
            "En vacances"
        )
        assert VacancesScolairesDemainSensor(coordinator).native_value == (
            "Pas en vacances"
        )


def test_tomorrow_is_the_first_day_of_the_holidays():
    coordinator = _coordinator(make_entry(), DATA)

    with freeze_time("2026-11-07 12:00:00"):
        assert VacancesScolairesAujourdHuiSensor(coordinator).native_value == (
            "Pas en vacances"
        )
        assert VacancesScolairesDemainSensor(coordinator).native_value == (
            "En vacances"
        )


def test_today_before_and_after_the_holidays():
    coordinator = _coordinator(make_entry(), DATA)
    sensor = VacancesScolairesAujourdHuiSensor(coordinator)

    with freeze_time("2026-10-01 12:00:00"):
        assert sensor.native_value == "Pas en vacances"
    with freeze_time("2026-12-01 12:00:00"):
        assert sensor.native_value == "Pas en vacances"


def test_day_sensors_follow_the_coordinator_data():
    coordinator = _coordinator(make_entry(), DATA)
    sensor = VacancesScolairesAujourdHuiSensor(coordinator)

    with freeze_time("2026-11-10 12:00:00"):
        assert sensor.native_value == "En vacances"
        coordinator.data = {
            **DATA,
            "start_date": "20 décembre 2026 à 00:00:00 UTC",
            "end_date": "03 janvier 2027 à 00:00:00 UTC",
        }
        assert sensor.native_value == "Pas en vacances"


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("n'importe quoi", "14 novembre 2026 à 22:00:00 UTC"),
        ("08 novembre 2026 à 00:00:00 UTC", ""),
        (None, None),
        (12345, 67890),
    ],
)
def test_day_sensors_are_unknown_when_dates_are_unusable(start, end):
    coordinator = _coordinator(
        make_entry(), {**DATA, "start_date": start, "end_date": end}
    )

    assert VacancesScolairesAujourdHuiSensor(coordinator).native_value is None
    assert VacancesScolairesDemainSensor(coordinator).native_value is None


# --- midnight refresh ----------------------------------------------------------


async def test_day_sensors_register_a_refresh_at_23_30_05(
    hass: HomeAssistant,
) -> None:
    sensor = VacancesScolairesAujourdHuiSensor(_coordinator(make_entry(), DATA))
    sensor.hass = hass

    with patch(
        "custom_components.vacances_scolaires.entity.async_track_point_in_utc_time"
    ) as track:
        await sensor.async_added_to_hass()

    track.assert_called_once()
    assert track.call_args.args[0] is hass
    assert track.call_args.args[1] == sensor._handle_midnight_update
    assert (
        track.call_args.args[2]
        .astimezone(ZoneInfo("Europe/Paris"))
        .time()
        .isoformat()
        == "23:30:05"
    )


async def test_midnight_refresh_rewrites_the_state() -> None:
    sensor = VacancesScolairesDemainSensor(_coordinator(make_entry(), DATA))

    with (
        patch.object(sensor, "async_write_ha_state") as write,
        patch.object(sensor, "_schedule_daily_update") as schedule,
    ):
        sensor._handle_midnight_update(MagicMock())

    write.assert_called_once()
    schedule.assert_called_once()


# --- duration_days (jours restants depuis le jour testé) --------------------------

# Noël 2026 (Nice) : du 19 décembre au 3 janvier inclus (reprise le 4)
NOEL = {
    "start_date": "18 décembre 2026 à 23:00:00 UTC",
    "end_date": "03 janvier 2027 à 23:00:00 UTC",
    "location": "Nice",
    "zone": "Zone B",
}


@freeze_time("2026-12-10 12:00:00")
def test_remaining_days_before_the_holidays_is_the_total_length():
    assert get_remaining_days(NOEL) == 16
    assert get_remaining_days(NOEL, 1) == 16


@freeze_time("2026-12-18 12:00:00")  # veille du début : demain = 1er jour
def test_remaining_days_tomorrow_on_the_first_day():
    assert get_remaining_days(NOEL, 0) == 16
    assert get_remaining_days(NOEL, 1) == 16


@freeze_time("2026-12-19 12:00:00")  # 1er jour : demain a un jour de moins
def test_remaining_days_tomorrow_has_one_day_less():
    assert get_remaining_days(NOEL, 0) == 16
    assert get_remaining_days(NOEL, 1) == 15


@freeze_time("2027-01-02 12:00:00")
def test_remaining_days_at_the_end():
    assert get_remaining_days(NOEL, 0) == 2
    assert get_remaining_days(NOEL, 1) == 1


@freeze_time("2027-01-03 12:00:00")  # dernier jour
def test_remaining_days_on_the_last_day():
    assert get_remaining_days(NOEL, 0) == 1
    assert get_remaining_days(NOEL, 1) == 0


@freeze_time("2026-12-19 22:29:00")  # 23:29 à Paris : toujours le 19
def test_remaining_days_before_the_switch_time():
    assert get_remaining_days(NOEL, 0) == 16
    assert get_remaining_days(NOEL, 1) == 15


@freeze_time("2026-12-19 22:31:00")  # 23:31 à Paris : le 20 compte déjà
def test_remaining_days_after_the_switch_time():
    assert get_remaining_days(NOEL, 0) == 15
    assert get_remaining_days(NOEL, 1) == 14


@freeze_time("2027-01-10 12:00:00")
def test_remaining_days_is_zero_after_the_holidays():
    assert get_remaining_days(NOEL) == 0


def test_remaining_days_is_none_without_dates():
    assert get_remaining_days({}) is None


@freeze_time("2026-11-10 12:00:00")
def test_demain_has_one_day_less_than_aujourdhui():
    coordinator = _coordinator(make_entry(), DATA)
    for sensor, expected in (
        (VacancesScolairesSensor(coordinator), 4),
        (VacancesScolairesAujourdHuiSensor(coordinator), 4),
        (VacancesScolairesDemainSensor(coordinator), 3),
    ):
        assert sensor.extra_state_attributes["duration_days"] == expected


# --- days before the next holidays -----------------------------------------------

# Toussaint 2026 (Paris) : du 17 octobre au 2 novembre (reprise)
NEXT = {
    **DATA,
    "start_date": "16 octobre 2026 à 22:00:00 UTC",
    "end_date": "01 novembre 2026 à 23:00:00 UTC",
    "on_vacation": False,
}


def _days(data=NEXT):
    return VacancesScolairesJoursAvantProchainesSensor(_coordinator(make_entry(), data))


@freeze_time("2026-10-10 12:00:00")
def test_days_until_next_holidays():
    assert _days().native_value == 7


@freeze_time("2026-10-10 21:29:00")  # 23:29 à Paris : toujours le 10
def test_days_until_next_before_the_switch_time():
    assert _days().native_value == 7


@freeze_time("2026-10-10 21:31:00")  # 23:31 à Paris : le 11 compte déjà
def test_days_until_next_after_the_switch_time():
    assert _days().native_value == 6


@freeze_time("2026-10-15 21:31:00")  # 23:31 le 15 : le 16 compte déjà
def test_days_until_next_the_evening_before():
    assert _days().native_value == 1


@freeze_time("2026-10-16 21:31:00")  # 23:31 le 16 : le 17 compte déjà = début
def test_days_until_next_is_zero_the_evening_before_the_start():
    assert _days().native_value == 0


@freeze_time("2026-10-25 12:00:00")
def test_days_until_next_is_zero_during_the_holidays():
    assert _days().native_value == 0


@freeze_time("2026-10-17 00:30:00")  # 02:30 à Paris, 1er jour des vacances
def test_days_until_next_is_zero_on_the_first_day():
    assert _days().native_value == 0


@freeze_time("2026-11-01 21:00:00")  # 22:00 le 1er : dernier jour des vacances
def test_days_until_next_is_zero_on_the_last_day():
    assert _days().native_value == 0


@freeze_time("2026-11-02 12:00:00")  # jour de reprise, données pas encore rafraîchies
def test_days_until_next_is_none_when_the_period_is_over():
    assert _days().native_value is None


def test_days_until_next_is_none_without_data():
    assert _days({}).native_value is None


def test_days_sensor_metadata():
    sensor = _days()
    assert sensor.unique_id.endswith("_days_until_next")
    assert sensor.name == "Jours avant prochaines vacances Paris"
    assert sensor.native_unit_of_measurement == "d"


async def test_days_sensor_refreshes_at_23_30_05(hass: HomeAssistant) -> None:
    sensor = _days()
    sensor.hass = hass

    with patch(
        "custom_components.vacances_scolaires.entity.async_track_point_in_utc_time"
    ) as track:
        await sensor.async_added_to_hass()

    track.assert_called_once()
    assert (
        track.call_args.args[2]
        .astimezone(ZoneInfo("Europe/Paris"))
        .time()
        .isoformat()
        == "23:30:05"
    )


def test_days_sensor_attributes():
    assert _days().extra_state_attributes == {
        "start_date": "16 octobre 2026 à 22:00:00 UTC",
        "end_date": "01 novembre 2026 à 23:00:00 UTC",
        "start_datetime": "2026-10-16T22:00:00+00:00",
        "end_datetime": "2026-11-01T23:00:00+00:00",
        "description": "Vacances de la Toussaint",
        "location": "Paris",
        "zone": "Zone C",
        "année_scolaire": "2026-2027",
    }


def test_days_sensor_attributes_without_data():
    assert _days({}).extra_state_attributes == {}


# --- le capteur principal suit la même règle que les autres (23:30) -------------

# Noël 2026 (Nice) : du 19 décembre 00:00 au 4 janvier 00:00 (reprise), heure de Paris
NOEL_DATA = {
    "state": "Zone B - Work",  # valeur périmée du coordinator
    "start_date": "18 décembre 2026 à 23:00:00 UTC",
    "end_date": "03 janvier 2027 à 23:00:00 UTC",
    "description": "Vacances de Noël",
    "location": "Nice",
    "zone": "Zone B",
    "annee_scolaire": "2026-2027",
    "on_vacation": False,  # valeur périmée du coordinator
}


def _main(data=NOEL_DATA):
    return VacancesScolairesSensor(_coordinator(make_entry(), data))


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        ("2026-12-18 08:00:00", "Zone B - Work"),  # vendredi, dernier jour d'école
        ("2026-12-18 22:29:00", "Zone B - Work"),  # 23:29 : le 18 compte encore
        ("2026-12-18 22:31:00", "Zone B - Holidays"),  # 23:31 : le 19 compte
        ("2026-12-19 11:00:00", "Zone B - Holidays"),
        ("2027-01-03 08:00:00", "Zone B - Holidays"),  # dimanche, dernier jour
        ("2027-01-03 22:29:00", "Zone B - Holidays"),
        ("2027-01-03 22:31:00", "Zone B - Work"),  # 23:31 : la reprise compte
        ("2027-01-04 11:00:00", "Zone B - Work"),
    ],
)
def test_main_sensor_state_is_computed_on_the_fly(now, expected):
    """L'état ne dépend pas du dernier rafraîchissement du coordinator."""
    with freeze_time(now):
        sensor = _main()
        assert sensor.native_value == expected
        assert sensor.extra_state_attributes["en_vacances"] is ("Holidays" in expected)


@pytest.mark.parametrize(
    "now",
    [
        "2026-12-18 08:00:00",
        "2026-12-18 22:31:00",
        "2026-12-19 11:00:00",
        "2027-01-03 08:00:00",
        "2027-01-03 22:31:00",
        "2027-01-04 11:00:00",
    ],
)
def test_main_sensor_and_days_until_next_agree(now):
    """Vacances en cours <=> le compte à rebours vaut 0."""
    with freeze_time(now):
        on_vacation = _main().extra_state_attributes["en_vacances"]
        days = _days(NOEL_DATA).native_value
    assert on_vacation is (days == 0)


def test_main_sensor_falls_back_on_the_coordinator_state_without_dates():
    sensor = _main({"state": "Zone B - Work", "zone": "Zone B", "on_vacation": False})
    assert sensor.native_value == "Zone B - Work"


async def test_main_sensor_refreshes_at_23_30_05(hass: HomeAssistant) -> None:
    sensor = _main()
    sensor.hass = hass

    with patch(
        "custom_components.vacances_scolaires.entity.async_track_point_in_utc_time"
    ) as track:
        await sensor.async_added_to_hass()

    track.assert_called_once()
    assert (
        track.call_args.args[2]
        .astimezone(ZoneInfo("Europe/Paris"))
        .time()
        .isoformat()
        == "23:30:05"
    )


def test_next_daily_refresh_uses_the_target_timezone() -> None:
    now = datetime.fromisoformat("2026-01-01T04:00:00+00:00")
    assert next_daily_refresh(
        now, ZoneInfo("America/Guadeloupe")
    ) == datetime.fromisoformat("2026-01-02T03:30:05+00:00")
