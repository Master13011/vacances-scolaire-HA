"""Binary sensor platform of the Vacances Scolaires integration."""

# pylint: disable=unused-argument  # signatures imposées par Home Assistant

from __future__ import annotations

from datetime import datetime

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_change

from .const import (
    DAYS_SENSOR_HOUR,
    DAYS_SENSOR_MINUTE,
    DAYS_SENSOR_SECOND,
    DOMAIN,
)
from .coordinator import (
    VacancesScolairesConfigEntry,
    VacancesScolairesDataUpdateCoordinator,
)
from .entity import VacancesScolairesEntity, get_entry_target
from .sensor import get_on_vacation


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VacancesScolairesConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Vacances Scolaires binary sensor.

    Parameters
    ----------
    hass : HomeAssistant
    entry : VacancesScolairesConfigEntry
    async_add_entities : AddEntitiesCallback

    Returns
    -------
    None
    """
    async_add_entities([VacancesScolairesOnVacationBinarySensor(entry.runtime_data)])


class VacancesScolairesOnVacationBinarySensor(
    VacancesScolairesEntity, BinarySensorEntity
):
    """On while the school is on holidays."""

    _attr_icon = "mdi:beach"

    def __init__(self, coordinator: VacancesScolairesDataUpdateCoordinator) -> None:
        """Initialize the binary sensor.

        Parameters
        ----------
        coordinator : VacancesScolairesDataUpdateCoordinator

        Returns
        -------
        None
        """
        config_type, target = get_entry_target(coordinator.config_entry)
        super().__init__(coordinator, f"{DOMAIN}_{config_type}_{target}_on_vacation")
        self._attr_name = f"En vacances {target}"

    async def async_added_to_hass(self) -> None:
        """Re-evaluate every day at 23:30:05, like the other sensors.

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
        """Refresh the sensor state.

        Parameters
        ----------
        now : datetime

        Returns
        -------
        None
        """
        self.async_write_ha_state()

    @property
    def is_on(self) -> bool | None:
        """Return whether the school is on holiday.

        Returns
        -------
        bool | None
        """
        if not self.coordinator.data:
            return None
        return get_on_vacation(self.coordinator.data)
