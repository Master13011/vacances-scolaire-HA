"""Binary sensor platform of the Vacances Scolaires integration."""

# pylint: disable=unused-argument  # signatures imposées par Home Assistant

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
)
from .coordinator import (
    VacancesScolairesConfigEntry,
    VacancesScolairesDataUpdateCoordinator,
)
from .entity import VacancesScolairesDailyRefreshEntity, get_entry_target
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
    VacancesScolairesDailyRefreshEntity, BinarySensorEntity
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
