"""Tests of the ISO datetime attributes."""

from __future__ import annotations

from custom_components.vacances_scolaires.sensor import get_datetime_attributes

DATA = {
    "start_date": "17 octobre 2025 à 22:00:00 UTC",
    "end_date": "02 novembre 2025 à 23:00:00 UTC",
}


def test_datetime_attributes_are_iso_utc():
    assert get_datetime_attributes(DATA) == {
        "start_datetime": "2025-10-17T22:00:00+00:00",
        "end_datetime": "2025-11-02T23:00:00+00:00",
    }


def test_datetime_attributes_are_none_when_dates_are_unreadable():
    assert get_datetime_attributes({"start_date": "n'importe quoi"}) == {
        "start_datetime": None,
        "end_datetime": None,
    }
