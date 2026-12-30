"""Client for the education.gouv.fr school calendar API."""

from __future__ import annotations

import asyncio
from datetime import date, datetime
from typing import Any, cast
from zoneinfo import ZoneInfo

import aiohttp

from .const import CONFIG_TYPE_LOCATION, CONFIG_TYPE_ZONE, ZONE_OPTIONS

API_URL = (
    "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "fr-en-calendrier-scolaire/records"
)
API_TIMEOUT = 10

# config type -> dataset field used to filter the records
_REFINE_FIELDS = {
    CONFIG_TYPE_LOCATION: "location",
    CONFIG_TYPE_ZONE: "zones",
}

_ZONE_ALIASES = {"Polynésie française": "Polynésie"}


class VacancesScolairesError(Exception):
    """Base error of the integration's API client."""


class VacancesScolairesApiError(VacancesScolairesError):
    """The API could not be reached or answered with an error."""


class VacancesScolairesNoDataError(VacancesScolairesError):
    """The API answered, but there is no record for this location/zone."""


async def _async_get_json(
    session: aiohttp.ClientSession, params: dict[str, str], context: str
) -> Any:
    """GET the records endpoint and return the decoded JSON body.

    Parameters
    ----------
    session : aiohttp.ClientSession
    params : dict[str | str]
    context : str

    Returns
    -------
    Any

    Raises
    ------
    VacancesScolairesApiError
        If a certain condition is met.
    VacancesScolairesApiError
        If response.status != 200
    VacancesScolairesApiError
        Re-Raised from TimeoutError
    VacancesScolairesNoDataError
        If response.status == 400
    """
    try:
        async with asyncio.timeout(API_TIMEOUT):
            async with session.get(API_URL, params=params) as response:
                if response.status == 400:
                    # The API rejects values it cannot parse as a facet value
                    raise VacancesScolairesNoDataError(f"Invalid query: {context}")
                if response.status != 200:
                    raise VacancesScolairesApiError(
                        f"Error communicating with API: {response.status}"
                    )
                return await response.json()
    except TimeoutError as err:
        raise VacancesScolairesApiError(
            "Timeout fetching Vacances Scolaires data"
        ) from err
    except (aiohttp.ClientError, ValueError) as err:
        raise VacancesScolairesApiError(f"Error communicating with API: {err}") from err


async def _async_fetch_distinct(
    session: aiohttp.ClientSession, field: str
) -> list[str]:
    """Return the distinct, non-empty values of a dataset field.

    Parameters
    ----------
    session : aiohttp.ClientSession
    field : str

    Returns
    -------
    list[str]

    Raises
    ------
    VacancesScolairesNoDataError
        If not values
    """
    data = await _async_get_json(
        session,
        {"select": field, "group_by": field, "limit": "100"},
        field,
    )
    results = data.get("results") if isinstance(data, dict) else None
    values = {
        r[field].strip()
        for r in results or []
        if isinstance(r, dict) and isinstance(r.get(field), str) and r[field].strip()
    }
    if not values:
        raise VacancesScolairesNoDataError(f"No {field} returned by the API")
    return sorted(values, key=str.casefold)


async def async_fetch_locations(session: aiohttp.ClientSession) -> list[str]:
    """Return the sorted list of locations (academies) known by the API.

    Parameters
    ----------
    session : aiohttp.ClientSession

    Returns
    -------
    list[str]
    """
    return await _async_fetch_distinct(session, "location")


async def async_fetch_zones(session: aiohttp.ClientSession) -> list[str]:
    """Return the list of zones known by the API.

    Zones listed in ``ZONE_OPTIONS`` come first, in that order (Zone A, B, C,
    Corse, overseas...), followed by any new zone alphabetically.

    Parameters
    ----------
    session : aiohttp.ClientSession

    Returns
    -------
    list[str]
    """
    zones = await _async_fetch_distinct(session, "zones")
    return sorted(
        zones,
        key=lambda z: (
            ZONE_OPTIONS.index(z) if z in ZONE_OPTIONS else len(ZONE_OPTIONS),
            z.casefold(),
        ),
    )


async def async_fetch_records(
    session: aiohttp.ClientSession,
    config_type: str,
    value: str,
    *,
    limit: int = 2,
    timezone_name: str | None = None,
) -> list[dict[str, Any]]:
    """Return the next school holidays records for a location or a zone.

    All query parameters are passed through ``params`` so that the user
    supplied ``value`` is always URL-encoded and can never add or alter
    another query parameter.

    Parameters
    ----------
    session : aiohttp.ClientSession
    config_type : str
    value : str
    limit : int, optional, default 2
    timezone_name : str | None, optional

    Returns
    -------
    list[dict[str | Any]]

    Raises
    ------
    VacancesScolairesError
        If field is None
    VacancesScolairesNoDataError
        If not results
    """
    field = _REFINE_FIELDS.get(config_type)
    if field is None:
        raise VacancesScolairesError(f"Invalid configuration type: {config_type}")

    api_value = (
        _ZONE_ALIASES.get(value, value) if config_type == CONFIG_TYPE_ZONE else value
    )
    today = (
        datetime.now(ZoneInfo(timezone_name)).date() if timezone_name else date.today()
    )
    params = {
        "where": f"end_date>=date'{today.isoformat()}'",
        "order_by": "start_date ASC",
        "limit": str(limit),
        "refine": f"{field}:{api_value}",
    }

    data = await _async_get_json(session, params, f"{field}: {api_value}")

    results = data.get("results") if isinstance(data, dict) else None
    if not results:
        raise VacancesScolairesNoDataError(f"No data for {field}: {value}")
    return cast("list[dict[str, Any]]", results)
