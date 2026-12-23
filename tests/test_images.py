"""Tests of the images of the periods."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.core import HomeAssistant

import custom_components.vacances_scolaires as integration
from custom_components.vacances_scolaires.sensor import VacancesScolairesSensor
from custom_components.vacances_scolaires.util import get_period_image

from .common import FETCH, make_entry, make_record

IMAGES = Path(integration.__file__).parent / "images"


@pytest.mark.parametrize(
    ("description", "image"),
    [
        ("Vacances de la Toussaint", "toussaint"),
        ("Vacances de Noël", "noel"),
        ("Vacances d'Hiver", "hiver"),
        ("Vacances de Printemps", "printemps"),
        ("Vacances d'Été", "ete"),
        ("Pont de l'Ascension", "ecole"),
        (None, "ecole"),
    ],
)
def test_image_of_the_period_during_the_holidays(description, image):
    assert get_period_image(description, True) == image


@pytest.mark.parametrize("on_vacation", [False, None])
def test_school_image_outside_the_holidays(on_vacation):
    assert get_period_image("Vacances de Noël", on_vacation) == "ecole"


@pytest.mark.parametrize(
    "image", ["toussaint", "noel", "hiver", "printemps", "ete", "ecole"]
)
def test_image_files_exist(image):
    assert (IMAGES / f"{image}.webp").is_file()


async def test_images_and_card_are_served_by_the_integration(frontend_loaded):
    hass = MagicMock()
    hass.http.async_register_static_paths = AsyncMock()

    with patch.object(
        integration,
        "async_get_integration",
        AsyncMock(return_value=MagicMock(version="1.2.3")),
    ):
        assert await integration.async_setup(hass, {})

    paths = {
        c.url_path: Path(c.path)
        for c in hass.http.async_register_static_paths.call_args.args[0]
    }
    assert paths == {
        "/vacances_scolaires/images": IMAGES,
        "/vacances_scolaires/frontend": IMAGES.parent / "frontend",
    }
    assert (IMAGES.parent / "frontend" / "vacances-scolaires-card.js").is_file()
    frontend_loaded.assert_called_once_with(
        hass, "/vacances_scolaires/frontend/vacances-scolaires-card.js?v=1.2.3"
    )


@pytest.mark.parametrize(
    ("on_vacation", "description", "picture"),
    [
        (True, "Vacances de Noël", "noel"),
        (False, "Vacances de Noël", "ecole"),
    ],
)
async def test_main_sensor_picture(
    hass: HomeAssistant, on_vacation, description, picture
) -> None:
    entry = make_entry()
    entry.add_to_hass(hass)
    record = make_record(on_vacation=on_vacation, description=description)
    with patch(FETCH, return_value=[record]):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    sensor = VacancesScolairesSensor(entry.runtime_data)
    assert sensor.entity_picture == f"/vacances_scolaires/images/{picture}.webp"
