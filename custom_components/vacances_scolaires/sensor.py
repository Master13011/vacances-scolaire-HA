"""Sensor platform of the Vacances Scolaires integration."""

# pylint: disable=unused-argument  # signatures imposées par Home Assistant

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_change

from .const import (
    ATTR_ANNEE_SCOLAIRE,
    ATTR_DESCRIPTION,
    ATTR_DURATION_DAYS,
    ATTR_EN_VACANCES,
    ATTR_END_DATE,
    ATTR_END_DATETIME,
    ATTR_LOCATION,
    ATTR_START_DATE,
    ATTR_START_DATETIME,
    ATTR_ZONE,
    DAYS_SENSOR_HOUR,
    DAYS_SENSOR_MINUTE,
    DAYS_SENSOR_SECOND,
    DOMAIN,
    IMAGES_URL,
)
from .coordinator import (
    VacancesScolairesConfigEntry,
    VacancesScolairesDataUpdateCoordinator,
    get_data_timezone,
    get_reference_date,
    is_on_vacation,
)
from .entity import VacancesScolairesEntity, get_entry_target
from .util import get_period_image


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VacancesScolairesConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Vacances Scolaires sensors.

    Parameters
    ----------
    hass : HomeAssistant
    entry : VacancesScolairesConfigEntry
    async_add_entities : AddEntitiesCallback

    Returns
    -------
    None
    """
    coordinator = entry.runtime_data
    async_add_entities(
        [
            VacancesScolairesSensor(coordinator),
            VacancesScolairesAujourdHuiSensor(coordinator),
            VacancesScolairesDemainSensor(coordinator),
            VacancesScolairesJoursAvantProchainesSensor(coordinator),
        ]
    )


def convert_to_iso_format(date_str: str) -> str:
    """Convertit une date au format '28 mai 2025 à 22:00:00 UTC' en ISO '2025-05-28T22:00:00'.

    Parameters
    ----------
    date_str : str

    Returns
    -------
    str
    """
    mois = {
        "janvier": "01",
        "février": "02",
        "mars": "03",
        "avril": "04",
        "mai": "05",
        "juin": "06",
        "juillet": "07",
        "août": "08",
        "septembre": "09",
        "octobre": "10",
        "novembre": "11",
        "décembre": "12",
    }

    parts = date_str.split(" ")
    if len(parts) < 6:
        return ""

    day, month_str, year, _, time_str, _ = parts
    month = mois.get(month_str.lower(), "01")
    return f"{year}-{month}-{day}T{time_str}"


def parse_period(data: dict[str, Any]) -> tuple[datetime, datetime] | None:
    """Return (start, end) in UTC from the ``start_date``/``end_date`` attributes.

    Parameters
    ----------
    data : dict[str | Any]

    Returns
    -------
    tuple[datetime | datetime] | None
    """
    start_str = data.get("start_date")
    end_str = data.get("end_date")
    if not isinstance(start_str, str) or not isinstance(end_str, str):
        return None
    try:
        start = datetime.fromisoformat(convert_to_iso_format(start_str))
        end = datetime.fromisoformat(convert_to_iso_format(end_str))
    except ValueError:
        return None
    return start.replace(tzinfo=UTC), end.replace(tzinfo=UTC)


def get_datetime_attributes(data: dict[str, Any]) -> dict[str, str | None]:
    """Start and end of the period as ISO 8601 UTC strings (None if unreadable).

    Parameters
    ----------
    data : dict[str | Any]

    Returns
    -------
    dict[str | str | None]
    """
    start, end = parse_period(data) or (None, None)
    return {
        ATTR_START_DATETIME: start.isoformat() if start else None,
        ATTR_END_DATETIME: end.isoformat() if end else None,
    }


def get_remaining_days(data: dict[str, Any], day_offset: int = 0) -> int | None:
    """Days of the period left from the checked day, up to the return to school.

    The checked day is today + ``day_offset`` (0 for today, 1 for tomorrow) and
    counts in the result (from 23:30:05, the next day counts as "today"). Before the start of the
    holidays, this is the total length of the period. Computed from the start/end attributes only.

    Parameters
    ----------
    data : dict[str | Any]
    day_offset : int, optional, default 0

    Returns
    -------
    int | None
    """
    period = parse_period(data)
    if period is None:
        return None

    tz = ZoneInfo(get_data_timezone(data))
    target = get_reference_date(tz) + timedelta(days=day_offset)
    start = period[0].astimezone(tz).date()
    end = period[1].astimezone(tz).date()  # day of the return to school

    if target < start:
        return (end - start).days
    return max((end - target).days, 0)


def get_on_vacation(data: dict[str, Any]) -> bool | None:
    """Return whether the reference day is in the holidays (live computation).

    Computed from the start/end attributes, so it flips at the 23:30:05 refresh
    and not only when the coordinator refreshes. Falls back on the value of the
    coordinator when the dates cannot be read.

    Parameters
    ----------
    data : dict[str | Any]

    Returns
    -------
    bool | None
    """
    period = parse_period(data)
    if period is None:
        return data.get("on_vacation")
    return is_on_vacation(*period, ZoneInfo(get_data_timezone(data)))


class VacancesScolairesSensorBase(VacancesScolairesEntity, SensorEntity):
    """Common behaviour of the Vacances Scolaires sensors."""

    # Suffix appended to the historical unique_id (kept unchanged so that
    # existing entities are not recreated).
    _unique_id_suffix = ""
    # Prefix of the entity name; the device name ("Vacances Scolaires") is
    # prepended by Home Assistant, which gives the historical names:
    # "Vacances Scolaires Paris", "Vacances Scolaires Aujourd'hui Paris"...
    _name_prefix = ""
    # Day checked by the sensor, relative to today (0 = today, 1 = tomorrow).
    _day_offset = 0

    def __init__(self, coordinator: VacancesScolairesDataUpdateCoordinator) -> None:
        """Initialize the sensor.

        Parameters
        ----------
        coordinator : VacancesScolairesDataUpdateCoordinator

        Returns
        -------
        None
        """
        config_type, target = get_entry_target(coordinator.config_entry)
        super().__init__(
            coordinator,
            f"{DOMAIN}_{config_type}_{target}{self._unique_id_suffix}",
        )
        self._attr_name = f"{self._name_prefix} {target}".strip()

    async def async_added_to_hass(self) -> None:
        """Register the daily update callback (23:30:05).

        Returns
        -------
        None
        """
        await super().async_added_to_hass()

        self.async_on_remove(
            async_track_time_change(
                self.hass,
                self._handle_daily_update,
                hour=DAYS_SENSOR_HOUR,
                minute=DAYS_SENSOR_MINUTE,
                second=DAYS_SENSOR_SECOND,
            )
        )

    @callback
    def _handle_daily_update(self, now: datetime) -> None:
        """Force state refresh at the configured time.

        Parameters
        ----------
        now : datetime

        Returns
        -------
        None
        """
        self.async_write_ha_state()

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the sensor attributes.

        Returns
        -------
        dict[str | Any]
        """
        if not self.coordinator.data:
            return {}
        data = self.coordinator.data
        return {
            ATTR_START_DATE: data.get("start_date"),
            ATTR_END_DATE: data.get("end_date"),
            **get_datetime_attributes(data),
            ATTR_DESCRIPTION: data.get("description"),
            ATTR_LOCATION: data.get("location"),
            ATTR_ZONE: data.get("zone"),
            ATTR_ANNEE_SCOLAIRE: data.get("annee_scolaire"),
            ATTR_EN_VACANCES: get_on_vacation(data),
            ATTR_DURATION_DAYS: get_remaining_days(data, self._day_offset),
        }


class VacancesScolairesSensor(VacancesScolairesSensorBase):
    """Main sensor: current or next school holidays."""

    _attr_translation_key = "vacances_scolaires"
    _attr_icon = "mdi:school"

    @property
    def entity_picture(self) -> str | None:
        """Image of the current period, or of the school outside the holidays."""
        data = self.coordinator.data
        if not data:
            return None
        image = get_period_image(data.get("description"), get_on_vacation(data))
        return f"{IMAGES_URL}/{image}.webp"

    @property
    def native_value(self) -> str | None:
        """Return the current holiday status.

        Returns
        -------
        str | None
        """
        data = self.coordinator.data
        if not data:
            return None
        on_vacation = get_on_vacation(data)
        zone = data.get("zone")
        if on_vacation is None or zone is None:
            return data.get("state")
        return f"{zone} - {'Holidays' if on_vacation else 'Work'}"


class VacancesScolairesDaySensor(VacancesScolairesSensorBase):
    """Sensor telling whether a given day (today, tomorrow...) is a holiday."""

    _day_offset = 0

    # Alias historique du callback de rafraîchissement quotidien (hérité de la base)
    _handle_midnight_update = VacancesScolairesSensorBase._handle_daily_update

    @property
    def native_value(self) -> str | None:
        """Return whether the given day is a holiday.

        The day is relative to the reference day, which moves to the next day
        at 23:30:05 (local time of the location), like the other sensors.

        Returns
        -------
        str | None
        """
        if not self.coordinator.data:
            return None
        period = parse_period(self.coordinator.data)
        if period is None:
            return None

        tz = ZoneInfo(get_data_timezone(self.coordinator.data))
        target = get_reference_date(tz) + timedelta(days=self._day_offset)
        start = period[0].astimezone(tz).date()
        end = period[1].astimezone(tz).date()  # jour de la reprise
        return "En vacances" if start <= target < end else "Pas en vacances"


class VacancesScolairesAujourdHuiSensor(VacancesScolairesDaySensor):
    """Sensor for 'Are we on vacation today?'."""

    _day_offset = 0
    _unique_id_suffix = "_today"
    _name_prefix = "Aujourd'hui"
    _attr_icon = "mdi:calendar-today"


class VacancesScolairesDemainSensor(VacancesScolairesDaySensor):
    """Sensor for 'Are we on vacation tomorrow?'."""

    _day_offset = 1
    _unique_id_suffix = "_tomorrow"
    _name_prefix = "Demain"
    _attr_icon = "mdi:calendar-arrow-right"


class VacancesScolairesJoursAvantProchainesSensor(VacancesScolairesSensorBase):
    """Number of days before the next school holidays.

    Computed from the ``start_date`` / ``end_date`` attributes only (no extra
    API request). From 23:30:05 (local time) the next day counts as "today".
    The state is 0 while on holidays.
    """

    _unique_id_suffix = "_days_until_next"
    _name_prefix = "Jours avant prochaines vacances"
    _attr_icon = "mdi:calendar-clock"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.DAYS

    @property
    def native_value(self) -> int | None:
        """Days before the holidays; 0 while on holidays; None if unknown.

        Returns
        -------
        int | None
        """
        if not self.coordinator.data:
            return None
        period = parse_period(self.coordinator.data)
        if period is None:
            return None

        tz = ZoneInfo(get_data_timezone(self.coordinator.data))
        today = get_reference_date(tz)

        start = period[0].astimezone(tz).date()
        end = period[1].astimezone(tz).date()  # jour de la reprise
        if start > today:
            return (start - today).days
        if today < end:
            return 0  # en période de vacances
        return None  # période terminée, en attente du rafraîchissement

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Attributes of the record the countdown is based on.

        Returns
        -------
        dict[str | Any]
        """
        if not self.coordinator.data:
            return {}
        data = self.coordinator.data
        return {
            ATTR_START_DATE: data.get("start_date"),
            ATTR_END_DATE: data.get("end_date"),
            **get_datetime_attributes(data),
            ATTR_DESCRIPTION: data.get("description"),
            ATTR_LOCATION: data.get("location"),
            ATTR_ZONE: data.get("zone"),
            ATTR_ANNEE_SCOLAIRE: data.get("annee_scolaire"),
        }
