"""Measurement sources: chemistries measured by another integration.

A monitor sitting in the water (a Seneye) measures some chemistries on its
own, every half hour. Rather than filing each reading as a test, the
aquarium's chemistry sensor follows the entity: it shows the newest of the
last recorded test and of that measurement (see ChemistrySensor).

Where the entity comes from, for one chemistry:

1. ``monitoring.sources[<chemistry>]`` of the aquarium document: an entity
   id, or None to turn the source off (no automatic link either);
2. left out, the entity of a device placed in the aquarium whose platform
   is known (SOURCE_PLATFORMS), found by the unique_id suffix its
   integration gives it: placing a Seneye on a view is enough.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from typing import Any

from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er

from .const import CHEMISTRIES, SOURCE_PLATFORMS
from .doser.regulation_core import unit_factor
from .models import placed_devices

_INVALID = (None, "", STATE_UNAVAILABLE, STATE_UNKNOWN)


@dataclass(frozen=True)
class Measurement:
    """A value read from a source entity."""

    value: float
    at: datetime
    entity_id: str


def automatic_sources(
    entries: Iterable[er.RegistryEntry], device_ids: Iterable[str]
) -> dict[str, str]:
    """Chemistry -> entity id, from the entities of the placed devices.

    The first placed device measuring a chemistry wins (views order).
    """
    order = {device_id: pos for pos, device_id in enumerate(device_ids)}
    found: dict[str, tuple[int, str]] = {}
    for entry in entries:
        pos = order.get(entry.device_id or "")
        suffixes = SOURCE_PLATFORMS.get(entry.platform)
        if pos is None or suffixes is None or entry.disabled_by is not None:
            continue
        for chemistry, suffix in suffixes.items():
            if entry.unique_id.endswith(suffix) and (
                chemistry not in found or pos < found[chemistry][0]
            ):
                found[chemistry] = (pos, entry.entity_id)
    return {chemistry: entity_id for chemistry, (_, entity_id) in found.items()}


def resolve_sources(hass: HomeAssistant, doc: Mapping[str, Any]) -> dict[str, str]:
    """Chemistry -> source entity id of an aquarium (only the ones it has)."""
    explicit: Mapping[str, str | None] = (doc.get("monitoring") or {}).get(
        "sources"
    ) or {}
    devices = placed_devices(dict(doc))
    automatic: dict[str, str] = {}
    if devices and any(c not in explicit for c in CHEMISTRIES):
        registry = er.async_get(hass)
        entries = [
            entry
            for device_id in devices
            for entry in er.async_entries_for_device(registry, device_id)
        ]
        automatic = automatic_sources(entries, devices)
    sources: dict[str, str] = {}
    for chemistry in CHEMISTRIES:
        if chemistry in explicit:
            entity_id = explicit[chemistry]
        else:
            entity_id = automatic.get(chemistry)
        if entity_id:
            sources[chemistry] = entity_id
    return sources


def measurement(
    state: State | None, decimals: int, unit: str | None = None
) -> Measurement | None:
    """The numeric reading of a source, None when it has none.

    Given in ``unit``, the one the chemistry is counted in: a Seneye gives its
    NH4 in ppb or in ppm, as set in the options of its integration.
    """
    if state is None or state.state in _INVALID:
        return None
    try:
        value = float(state.state)
    except ValueError:
        return None
    if not isfinite(value):
        return None
    if unit is not None:
        value *= unit_factor(state.attributes.get(ATTR_UNIT_OF_MEASUREMENT), unit)
    # A monitor re-sends an unchanged value: it was still measured then.
    return Measurement(round(value, decimals), state.last_updated, state.entity_id)
