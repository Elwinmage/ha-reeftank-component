"""Catalog sections the dosers read.

The water tests (test kits and their reading tables) and the parameters
(targets, tolerances, steps, largest daily change) for the assisted dosing,
the supplements for the bottles of the heads (doser/supplements.py), of the
ReefTech catalog
(reeftech-catalog), downloaded and kept up to date like in the redsea and
aquamedic integrations: one shared pack per section under
``<config>/reeftech_catalog/pack/``, the built-in snapshots
(``catalog_builtin_<section>/``) before
the first download and offline, the user layers of the catalog editors.

The sections are named in their folders and URLs (``by_section``): the plain
names (``<config>/reeftank/catalog/``) are those of the species catalog, and
so is the ``reeftank/catalog`` websocket command: these sections answer on
``reeftank/dosing/catalog``.

They are only set up when a doser is driven (doser/): the catalog device and
its update entities would mean nothing to the other users. ``catalog_tables``
receives the new view of a section each time it is loaded or updated.
"""

from __future__ import annotations

from typing import Final

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from . import catalog_tables
from .catalog_runtime import (
    CatalogSpec,
    async_setup_catalog,
    async_unload_catalog,
    get_updater,
    signal_catalog_changed,
)
from .const import DOMAIN

#: Prefix of the websocket commands of these sections
WEBSOCKET: Final = f"{DOMAIN}/dosing"

WATER_TESTS_CATALOG: Final = CatalogSpec(
    DOMAIN,
    "water_tests",
    "ReefTank water tests catalog",
    by_section=True,
    device_title="ReefTank dosing catalog",
    websocket=WEBSOCKET,
)
PARAMETERS_CATALOG: Final = CatalogSpec(
    DOMAIN,
    "parameters",
    "ReefTank parameters catalog",
    by_section=True,
    websocket=WEBSOCKET,
)
#: The bottles of the heads (doser/supplements.py)
SUPPLEMENTS_CATALOG: Final = CatalogSpec(
    DOMAIN,
    "supplements",
    "ReefTank supplements catalog",
    by_section=True,
    websocket=WEBSOCKET,
)
#: In the order they are set up: the first one names the catalog device
CATALOGS: Final[tuple[CatalogSpec, ...]] = (
    WATER_TESTS_CATALOG,
    PARAMETERS_CATALOG,
    SUPPLEMENTS_CATALOG,
)
#: Sections the regulation reads (catalog_tables)
_TABLE_SECTIONS: Final = (WATER_TESTS_CATALOG.section, PARAMETERS_CATALOG.section)


def is_set_up(hass: HomeAssistant) -> bool:
    """Whether the sections are set up (a doser was driven at start-up)."""
    return get_updater(hass, DOMAIN, WATER_TESTS_CATALOG.section) is not None


@callback
def _install(hass: HomeAssistant, spec: CatalogSpec) -> None:
    """Give the regulation the loaded view of a section."""
    updater = get_updater(hass, DOMAIN, spec.section)
    if updater is not None and spec.section in _TABLE_SECTIONS:
        catalog_tables.install(spec.section, updater.view)


async def async_setup_catalogs(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Start the updater of both sections and follow them."""
    for spec in CATALOGS:
        await async_setup_catalog(hass, entry, spec)
        _install(hass, spec)
        entry.async_on_unload(
            async_dispatcher_connect(
                hass,
                signal_catalog_changed(DOMAIN, spec.section),
                lambda spec=spec: _install(hass, spec),  # type: ignore[misc]
            )
        )


async def async_unload_catalogs(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Stop the updaters; the regulation falls back to the built-in snapshots."""
    if not is_set_up(hass):
        return
    for spec in CATALOGS:
        await async_unload_catalog(hass, entry, spec)
    catalog_tables.reset()
