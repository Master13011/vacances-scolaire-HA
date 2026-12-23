"""The Vacances Scolaires integration."""

# pylint: disable=unused-argument  # signatures imposées par Home Assistant

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import (
    CARD_FILE,
    CONF_CREATE_CALENDAR,
    DOMAIN,
    FRONTEND_URL,
    IMAGES_URL,
    PLATFORMS,
)
from .coordinator import (
    VacancesScolairesConfigEntry,
    VacancesScolairesDataUpdateCoordinator,
)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the images and the Lovelace card, and load the card on every dashboard."""
    folder = Path(__file__).parent
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(IMAGES_URL, str(folder / "images"), True),
            StaticPathConfig(FRONTEND_URL, str(folder / "frontend"), True),
        ]
    )
    integration = await async_get_integration(hass, DOMAIN)
    # The version in the URL refreshes the browser cache after an update
    add_extra_js_url(hass, f"{FRONTEND_URL}/{CARD_FILE}?v={integration.version}")
    return True


def _get_platforms(entry: VacancesScolairesConfigEntry) -> list[Platform]:
    """Return the platforms enabled for this config entry.

    Parameters
    ----------
    entry : VacancesScolairesConfigEntry

    Returns
    -------
    list[Platform]
    """
    platforms = list(PLATFORMS)
    if entry.data.get(CONF_CREATE_CALENDAR):
        platforms.append(Platform.CALENDAR)
    return platforms


async def async_setup_entry(
    hass: HomeAssistant, entry: VacancesScolairesConfigEntry
) -> bool:
    """Set up Vacances Scolaires from a config entry.

    Parameters
    ----------
    hass : HomeAssistant
    entry : VacancesScolairesConfigEntry

    Returns
    -------
    bool
    """
    coordinator = VacancesScolairesDataUpdateCoordinator(hass, entry)

    # Raises ConfigEntryNotReady by itself if the first refresh fails
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, _get_platforms(entry))

    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: VacancesScolairesConfigEntry
) -> bool:
    """Unload a config entry.

    Parameters
    ----------
    hass : HomeAssistant
    entry : VacancesScolairesConfigEntry

    Returns
    -------
    bool
    """
    return await hass.config_entries.async_unload_platforms(
        entry, _get_platforms(entry)
    )
