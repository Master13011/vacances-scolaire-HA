"""Vacances Scolaires Calendar platform."""

# pylint: disable=unused-argument  # signatures imposées par Home Assistant

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from zoneinfo import ZoneInfo

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import (
    VacancesScolairesConfigEntry,
    VacancesScolairesDataUpdateCoordinator,
    get_timezone,
)
from .entity import VacancesScolairesEntity, get_entry_target


# Fonction pour convertir la date dans le bon format et ajouter un fuseau horaire
def convert_to_iso_format(date_str: str, location: str | None = None) -> str:
    # Créer un dictionnaire pour les mois en français
    """Convert a French date string to ISO 8601 format.

    Parameters
    ----------
    date_str : str
    location : str | None, optional, default None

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

    # Extraire les parties de la date
    day, month_str, year, _, time_str, _ = date_str.split(" ")

    # Convertir le mois en chiffre
    month = mois[month_str.lower()]

    # Créer la chaîne avec le format ISO attendu
    iso_format_date = f"{year}-{month}-{day}T{time_str}"

    # Retourner la date au format ISO
    return iso_format_date


class VacancesScolairesCalendar(VacancesScolairesEntity, CalendarEntity):
    """Vacances Scolaires Calendar class."""

    def __init__(self, coordinator: VacancesScolairesDataUpdateCoordinator) -> None:
        # The unique_id is unchanged so that existing calendars are kept.
        # The device name ("Vacances Scolaires") is prepended by Home
        # Assistant, which gives "Vacances Scolaires Paris".
        """Initialize the calendar entity.

        Parameters
        ----------
        coordinator : VacancesScolairesDataUpdateCoordinator

        Returns
        -------
        None
        """
        entry = coordinator.config_entry
        super().__init__(coordinator, f"{entry.entry_id}_calendar")
        _, target = get_entry_target(entry)
        self._attr_name = target

    @property
    def event(self) -> CalendarEvent | None:
        """Return the next upcoming event.

        Returns
        -------
        CalendarEvent | None
        """
        if self.coordinator.data:
            start_date_str = self.coordinator.data["start_date"]
            end_date_str = self.coordinator.data["end_date"]
            location = self.coordinator.data[
                "location"
            ]  # Localisation pour déterminer le fuseau horaire

            # Récupérer le fuseau horaire correspondant à la localisation
            timezone = get_timezone(location)  # Utiliser le fuseau horaire dynamique

            # Convertir les dates en datetime et appliquer le fuseau horaire
            start_date = (
                datetime.fromisoformat(convert_to_iso_format(start_date_str, location))
                .replace(tzinfo=UTC)
                .astimezone(ZoneInfo(timezone))
            )
            end_date = (
                datetime.fromisoformat(convert_to_iso_format(end_date_str, location))
                .replace(tzinfo=UTC)
                .astimezone(ZoneInfo(timezone))
            )

            return CalendarEvent(
                start=start_date,
                end=end_date,
                summary=self.coordinator.data["description"],
            )
        return None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Get all events in a specific time frame.

        Parameters
        ----------
        hass : HomeAssistant
        start_date : datetime
        end_date : datetime

        Returns
        -------
        list[CalendarEvent]
        """
        events = []
        if self.coordinator.data:
            start_date_str = self.coordinator.data["start_date"]
            end_date_str = self.coordinator.data["end_date"]
            location = self.coordinator.data[
                "location"
            ]  # Localisation pour déterminer le fuseau horaire

            # Récupérer le fuseau horaire correspondant à la localisation
            timezone = get_timezone(location)  # Utiliser le fuseau horaire dynamique

            # Convertir les dates en datetime et appliquer le fuseau horaire
            event_start = (
                datetime.fromisoformat(convert_to_iso_format(start_date_str, location))
                .replace(tzinfo=UTC)
                .astimezone(ZoneInfo(timezone))
            )
            event_end = (
                datetime.fromisoformat(convert_to_iso_format(end_date_str, location))
                .replace(tzinfo=UTC)
                .astimezone(ZoneInfo(timezone))
            )

            if start_date <= event_end and end_date >= event_start:
                event = CalendarEvent(
                    start=event_start,
                    end=event_end,
                    summary=self.coordinator.data["description"],
                )
                events.append(event)
        return events

    async def async_create_event(self, **kwargs: Any) -> None:
        """Create a calendar event.

        Parameters
        ----------
        kwargs : Any

        Returns
        -------
        None
        """
        raise NotImplementedError

    async def async_update_event(
        self,
        uid: str,
        event: dict[str, Any],
        recurrence_id: str | None = None,
        recurrence_range: str | None = None,
    ) -> None:
        """Update a calendar event.

        Parameters
        ----------
        uid : str
        event : dict[str | Any]
        recurrence_id : str | None, optional, default None
        recurrence_range : str | None, optional, default None

        Returns
        -------
        None
        """
        raise NotImplementedError

    async def async_delete_event(
        self,
        uid: str,
        recurrence_id: str | None = None,
        recurrence_range: str | None = None,
    ) -> None:
        """Delete a calendar event.

        Parameters
        ----------
        uid : str
        recurrence_id : str | None, optional, default None
        recurrence_range : str | None, optional, default None

        Returns
        -------
        None
        """
        raise NotImplementedError


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VacancesScolairesConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Vacances Scolaires Calendar platform.

    Parameters
    ----------
    hass : HomeAssistant
    entry : VacancesScolairesConfigEntry
    async_add_entities : AddEntitiesCallback

    Returns
    -------
    None
    """
    async_add_entities([VacancesScolairesCalendar(entry.runtime_data)])
