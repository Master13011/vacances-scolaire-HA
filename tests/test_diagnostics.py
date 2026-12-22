"""Tests of the diagnostics."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.core import HomeAssistant

from custom_components.vacances_scolaires.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .common import FETCH, make_entry, make_record


async def test_diagnostics(hass: HomeAssistant) -> None:
    entry = make_entry()
    entry.add_to_hass(hass)
    with patch(FETCH, return_value=[make_record()]):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    result = await async_get_config_entry_diagnostics(hass, entry)

    assert result["entry"]["data"]["location"] == "Paris"
    assert result["last_update_success"] is True
    assert result["data"]["description"] == "Vacances de Test"
