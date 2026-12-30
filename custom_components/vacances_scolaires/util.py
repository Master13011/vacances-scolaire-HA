"""Small helpers shared by the Vacances Scolaires modules."""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from typing import Any

import voluptuous as vol

from .const import (
    DEFAULT_UPDATE_INTERVAL,
    IMAGE_SCHOOL,
    MAX_UPDATE_INTERVAL,
    MIN_UPDATE_INTERVAL,
)

# Word found in the description of the period -> image name
_PERIOD_IMAGES = {
    "toussaint": "toussaint",
    "noel": "noel",
    "hiver": "hiver",
    "printemps": "printemps",
    "paques": "printemps",
    "ete": "ete",
}


def normalize_text(text: str | None) -> str:
    """Return the text lower-cased and without accents.

    Parameters
    ----------
    text : str | None

    Returns
    -------
    str
    """
    if not text:
        return ""
    return (
        unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode("utf-8")
    ).lower()


def get_period_image(description: str | None, on_vacation: bool | None) -> str:
    """Return the image name for a period; the school one outside the holidays."""
    if on_vacation:
        words = set(re.findall(r"\w+", normalize_text(description)))
        for word, image in _PERIOD_IMAGES.items():
            if word in words:
                return image
    return IMAGE_SCHOOL


def sanitize_update_interval(value: Any) -> int:
    """Return a valid update interval (in hours).

    Protects against invalid values already stored in existing config entries
    (0 or negative values would make the coordinator refresh in a tight loop).

    Parameters
    ----------
    value : Any

    Returns
    -------
    int
    """
    try:
        hours = int(value)
    except (TypeError, ValueError):
        return DEFAULT_UPDATE_INTERVAL
    return min(max(hours, MIN_UPDATE_INTERVAL), MAX_UPDATE_INTERVAL)


UPDATE_INTERVAL_VALIDATOR = vol.All(
    vol.Coerce(int), vol.Range(min=MIN_UPDATE_INTERVAL, max=MAX_UPDATE_INTERVAL)
)


def convert_to_iso_format(date_str: str) -> str:
    """Convertit une date au format '28 mai 2025 à 22:00:00 UTC' en ISO '2025-05-28T22:00:00'.

    Parameters
    ----------
    date_str : str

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

    parts = date_str.split()
    if len(parts) != 6:
        return ""

    day, month_str, year, separator, time_str, timezone = parts
    month = mois.get(month_str.lower())
    if month is None or separator != "à" or timezone != "UTC":
        return ""
    iso_date = f"{year}-{month}-{day}T{time_str}"
    try:
        datetime.fromisoformat(iso_date)
    except ValueError:
        return ""
    return iso_date
