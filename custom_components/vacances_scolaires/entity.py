"""Base entity for the Vacances Scolaires integration."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import (
    ATTRIBUTION,
    CONF_CONFIG_TYPE,
    CONF_LOCATION,
    CONF_ZONE,
    CONFIG_TYPE_LOCATION,
    DAYS_SENSOR_HOUR,
    DAYS_SENSOR_MINUTE,
    DAYS_SENSOR_SECOND,
    DOMAIN,
)
from .coordinator import (
    VacancesScolairesConfigEntry,
    VacancesScolairesDataUpdateCoordinator,
    get_data_timezone,
)


def next_daily_refresh(now: datetime, timezone: ZoneInfo) -> datetime:
    """Return the next 23:30:05 refresh instant in UTC."""
    local_now = now.astimezone(timezone)
    refresh = datetime.combine(
        local_now.date(),
        time(DAYS_SENSOR_HOUR, DAYS_SENSOR_MINUTE, DAYS_SENSOR_SECOND),
        tzinfo=timezone,
    )
    if refresh <= local_now:
        refresh += timedelta(days=1)
    return refresh.astimezone(UTC)


def get_entry_target(entry: VacancesScolairesConfigEntry) -> tuple[str, str]:
    """Return (config type, location or zone name) of a config entry.

    Parameters
    ----------
    entry : VacancesScolairesConfigEntry

    Returns
    -------
    tuple[str | str]
    """
    config_type = entry.data.get(CONF_CONFIG_TYPE, CONFIG_TYPE_LOCATION)
    key = CONF_LOCATION if config_type == CONFIG_TYPE_LOCATION else CONF_ZONE
    return config_type, entry.data.get(key, "Unknown")


class VacancesScolairesEntity(
    CoordinatorEntity[VacancesScolairesDataUpdateCoordinator]
):
    """Base class of all Vacances Scolaires entities."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(
        self, coordinator: VacancesScolairesDataUpdateCoordinator, unique_id: str
    ) -> None:
        """Initialize the entity and attach it to the entry's device.

        Parameters
        ----------
        coordinator : VacancesScolairesDataUpdateCoordinator
        unique_id : str

        Returns
        -------
        None
        """
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = unique_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Vacances Scolaires",
            manufacturer="Master13011",
            model="API",
        )


class VacancesScolairesDailyRefreshEntity(VacancesScolairesEntity):
    """Entity whose state is rewritten every day at 23:30:05."""

    def __init__(
        self, coordinator: VacancesScolairesDataUpdateCoordinator, unique_id: str
    ) -> None:
        """Initialize the entity and its daily refresh handle."""
        super().__init__(coordinator, unique_id)
        self._daily_refresh_unsub: Callable[[], None] | None = None

    async def async_added_to_hass(self) -> None:
        """Register the daily update callback (23:30:05).

        Returns
        -------
        None
        """
        await super().async_added_to_hass()
        self.async_on_remove(self._cancel_daily_refresh)
        self._schedule_daily_update()

    def _schedule_daily_update(self) -> None:
        self._cancel_daily_refresh()
        self._daily_refresh_unsub = async_track_point_in_utc_time(
            self.hass,
            self._handle_daily_update,
            next_daily_refresh(
                dt_util.utcnow(),
                ZoneInfo(get_data_timezone(self.coordinator.data or {})),
            ),
        )

    def _cancel_daily_refresh(self) -> None:
        if self._daily_refresh_unsub is not None:
            self._daily_refresh_unsub()
            self._daily_refresh_unsub = None

    @callback
    def _handle_daily_update(self, now: datetime) -> None:  # pylint: disable=unused-argument
        """Force state refresh at the configured time.

        Parameters
        ----------
        now : datetime

        Returns
        -------
        None
        """
        self.async_write_ha_state()
        self._schedule_daily_update()
