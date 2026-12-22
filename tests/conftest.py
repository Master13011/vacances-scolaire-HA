"""Fixtures for the Vacances Scolaires tests."""

from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable loading of the custom integration in every test."""
    yield


@pytest.fixture(autouse=True)
def frontend_loaded(hass):
    """Consider the frontend as set up (its package is not installed in the tests)."""
    hass.config.components.add("frontend")
    with patch("custom_components.vacances_scolaires.add_extra_js_url") as add_url:
        yield add_url
