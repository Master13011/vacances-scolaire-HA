"""Diagnostics of the Vacances Scolaires integration."""

# pylint: disable=unused-argument  # signatures imposées par Home Assistant

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import VacancesScolairesConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: VacancesScolairesConfigEntry
) -> dict[str, Any]:
    """Return the config and the last data of the entry (nothing sensitive in it).

    Parameters
    ----------
    hass : HomeAssistant
    entry : VacancesScolairesConfigEntry

    Returns
    -------
    dict[str | Any]
    """
    coordinator = entry.runtime_data
    return {
        "entry": {"data": dict(entry.data), "options": dict(entry.options)},
        "update_interval": str(coordinator.update_interval),
        "last_update_success": coordinator.last_update_success,
        "data": coordinator.data,
    }
