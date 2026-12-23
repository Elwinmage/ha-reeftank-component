"""The assisted dosing entities of a head are shown when it is used.

They are twenty per head, next to those of the pump's own integration. While
the assisted dosing of a head is off they are hidden in the entity registry,
all but the select turning it on. Hidden, not disabled: they keep their state,
and ha-reef-card and the automations go on using them.
"""

from __future__ import annotations

from typing import Final

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from ..const import DOMAIN

_ALWAYS_SHOWN: Final = "regulation_mode"


def hidden_when_off(key: str) -> bool:
    """Whether an entity (its key) only serves a head in assisted dosing."""
    return key.startswith("regulation_") and key != _ALWAYS_SHOWN


@callback
def async_show_regulation(
    hass: HomeAssistant, device_id: str, head: int, shown: bool
) -> None:
    """Show or hide the assisted dosing entities of a head.

    What the user hid stays hidden.
    """
    ent_reg = er.async_get(hass)
    prefix = f"doser_{device_id}_{head}_"
    for entry in er.async_entries_for_device(
        ent_reg, device_id, include_disabled_entities=True
    ):
        if (
            entry.platform != DOMAIN
            or not entry.unique_id.startswith(prefix)
            or not hidden_when_off(entry.unique_id.removeprefix(prefix))
        ):
            continue
        if shown and entry.hidden_by is er.RegistryEntryHider.INTEGRATION:
            ent_reg.async_update_entity(entry.entity_id, hidden_by=None)
        elif not shown and entry.hidden_by is None:
            ent_reg.async_update_entity(
                entry.entity_id, hidden_by=er.RegistryEntryHider.INTEGRATION
            )
