"""Tests of the "on vacation" binary sensor."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant

from .common import FETCH, make_entry, make_record


@pytest.mark.parametrize(("on_vacation", "state"), [(True, "on"), (False, "off")])
async def test_binary_sensor_state(
    hass: HomeAssistant, on_vacation: bool, state: str
) -> None:
    entry = make_entry()
    entry.add_to_hass(hass)
    with patch(FETCH, return_value=[make_record(on_vacation=on_vacation)]):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    (entity_id,) = hass.states.async_entity_ids("binary_sensor")
    assert hass.states.get(entity_id).state == state
