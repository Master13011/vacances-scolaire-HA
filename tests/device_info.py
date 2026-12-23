"""Read a DeviceInfo field on every supported Home Assistant version."""

from typing import Any


def device_value(info: Any, key: str) -> Any:
    """Return a field of a TypedDict (old HA) or dataclass (2026.11+) DeviceInfo."""
    return info[key] if isinstance(info, dict) else getattr(info, key)
