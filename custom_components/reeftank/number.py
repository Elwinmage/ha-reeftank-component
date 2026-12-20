"""Numbers of the dosers: regulation settings, maintenance intervals."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .doser.entities import async_setup_doser_platform

if TYPE_CHECKING:
    from . import ReefTankConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ReefTankConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the numbers of the dosers' heads."""
    async_setup_doser_platform(hass, entry, async_add_entities, "number")
