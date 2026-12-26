"""Chihiros dosing pumps, as their Home Assistant integrations expose them.

Two integrations named ``chihiros`` drive these pumps, and reeftank changes
neither: everything is read from and written to their entities and services.

- TheMicDiet/chihiros-led-control ("themicdiet"): a ``set_dosing_schedule``
  service; before 2.0.0, a schedule editor made of entities, sent to the pump
  by its "save schedule" button.
- SH1FT-W/chihiros ("sh1ftw"): a ``set_dosing_program`` service, the last
  program sent kept on a "program" sensor.

Both name an entity by its translation key, and the head it belongs to only
in its unique id (``<address>_dosing_pump_<n>_<key>``), which the frontend
cannot see: this module maps the entities of each pump, head by head, under
the translation keys of TheMicDiet's integration (those of SH1FT-W's are
renamed), and reeftank publishes that map (the ``doser_heads`` sensor) for
ha-reef-card. The schedule is read and written in schedule.py.

The translation keys used here are checked against the integrations' own by ha-reef-card's scripts/check_third_party.py: the ``TK_*``
constants against TheMicDiet's, the ``SH_*`` ones against SH1FT-W's.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any, Final

from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

DOMAIN: Final = "chihiros"
MANUFACTURER: Final = "Chihiros"

# Unique id of a head entity: <address>_dosing_pump_<head>_<suffix>
_HEAD_RE: Final = re.compile(r"_dosing_pump_(\d+)_(.+)$")
# Index of a slot (timer time/volume, free window) in a unique id suffix
_SLOT_RE: Final = re.compile(r"(?:^|_)(\d+)(?:_|$)")

# Keys of the map: the translation keys of TheMicDiet's integration
TK_DOSE: Final = "pump_dose"  # button: dose now (the dose volume number)
TK_DOSE_VOLUME: Final = "pump_dose_volume"
TK_SCHEDULE: Final = "pump_schedule"  # switch: schedule running
TK_DOSED_TODAY: Final = "pump_dosed_today"  # sensor (mL)
TK_HA_DOSES: Final = "pump_ha_doses_today"  # sensor (mL, manual doses)
# sensor, legacy pumps only: single, auto, timer, free or inactive
TK_SCHEDULE_MODE: Final = "pump_schedule_mode"
TK_TOTAL: Final = "pump_total"  # sensor (mL)
TK_LAST_CALIBRATION: Final = "pump_last_calibration"  # sensor (timestamp)
TK_CONTAINER_SIZE: Final = "pump_container_size"  # number (mL)
TK_CONTAINER_REMAINING: Final = "pump_container_remaining"
TK_CONTAINER_LASTS: Final = "pump_container_lasts"  # sensor (days)
TK_CONTAINER_REFILLED: Final = "pump_container_refilled"  # button
TK_LIQUID: Final = "pump_liquid"  # text: what the head doses
# The schedule editor of TheMicDiet's integration before 2.0.0, gone from its
# repository: not TK_*, which are checked against it
V1_SCHEDULE_SAVE: Final = "pump_schedule_save"  # button: send the editor
V1_SCHEDULE_TYPE: Final = "pump_schedule_type"  # select
V1_SCHEDULE_DAYS: Final = "pump_schedule_days"  # select
V1_DAILY_DOSE: Final = "pump_daily_dose"  # number (mL/day)
V1_DOSE_TIME: Final = "pump_dose_time"  # time (single)
V1_HOURLY_MINUTE: Final = "pump_hourly_minute"  # number (24 hours)
V1_TIMER_TIME: Final = "pump_timer_time"  # time, one per slot
V1_TIMER_VOLUME: Final = "pump_timer_volume"  # number, one per slot
V1_WINDOW_START: Final = "pump_window_start"  # time, one per window
V1_WINDOW_END: Final = "pump_window_end"  # time, one per window
V1_WINDOW_COUNT: Final = "pump_window_count"  # number, one per window
# Not a key of TheMicDiet's: SH1FT-W's program sensor, in the map
MAP_PLAN: Final = "pump_plan"

# Translation keys of SH1FT-W's integration, renamed to the keys of the map
SH_DOSE: Final = "dose"  # button
SH_DOSE_VOLUME: Final = "dose_volume"  # number
SH_CAPACITY: Final = "capacity"  # number (mL)
SH_REFILL: Final = "refill"  # button
SH_ACTIVE: Final = "pump_active"  # switch
SH_DEVICE_TODAY: Final = "device_today"  # sensor (mL, the pump's counter)
SH_HA_TODAY: Final = "ha_today"  # sensor (mL, manual doses)
SH_DEVICE_TOTAL: Final = "device_total"  # sensor (mL)
SH_REMAINING: Final = "remaining"  # sensor (mL)
SH_DAYS_LEFT: Final = "days_left"  # sensor (days)
SH_PLAN: Final = "plan"  # sensor: last program sent, in its attributes
SH_LAST_CALIBRATION: Final = "last_calibration"  # sensor (timestamp)

# Keys a head has several of, one per slot (``pump_timer_volume_2``)
SLOT_KEYS: Final = (
    V1_TIMER_TIME,
    V1_TIMER_VOLUME,
    V1_WINDOW_START,
    V1_WINDOW_END,
    V1_WINDOW_COUNT,
)


@dataclass(frozen=True)
class Profile:
    """One of the integrations named ``chihiros``."""

    name: str
    # Translation key of a head's "dose now" button: tells the integration
    # (and a dosing pump from a lamp or a stirrer)
    dose_key: str
    # Its translation keys renamed to the keys of the map (others kept)
    keys: dict[str, str]
    # Keys of the map reeftank reads or writes: a missing one is reported
    used: tuple[str, ...]


THEMICDIET: Final = Profile(
    "themicdiet",
    TK_DOSE,
    {},
    (
        TK_DOSE,
        TK_SCHEDULE,
        TK_DOSED_TODAY,
        TK_LAST_CALIBRATION,
        TK_CONTAINER_SIZE,
        TK_LIQUID,
    ),
)

# The editor of a head, whole or absent (TheMicDiet's before 2.0.0)
V1_EDITOR: Final = (
    V1_SCHEDULE_SAVE,
    V1_SCHEDULE_TYPE,
    V1_SCHEDULE_DAYS,
    V1_DAILY_DOSE,
    V1_DOSE_TIME,
    V1_HOURLY_MINUTE,
    *SLOT_KEYS,
)

SH1FTW: Final = Profile(
    "sh1ftw",
    SH_DOSE,
    {
        SH_DOSE: TK_DOSE,
        SH_DOSE_VOLUME: TK_DOSE_VOLUME,
        SH_CAPACITY: TK_CONTAINER_SIZE,
        SH_REFILL: TK_CONTAINER_REFILLED,
        SH_ACTIVE: TK_SCHEDULE,
        SH_DEVICE_TODAY: TK_DOSED_TODAY,
        SH_HA_TODAY: TK_HA_DOSES,
        SH_DEVICE_TOTAL: TK_TOTAL,
        SH_REMAINING: TK_CONTAINER_REMAINING,
        SH_DAYS_LEFT: TK_CONTAINER_LASTS,
        SH_PLAN: MAP_PLAN,
        SH_LAST_CALIBRATION: TK_LAST_CALIBRATION,
    },
    (
        TK_DOSE,
        TK_SCHEDULE,
        MAP_PLAN,
        TK_DOSED_TODAY,
        TK_LAST_CALIBRATION,
        TK_CONTAINER_SIZE,
    ),
)

PROFILES: Final = (THEMICDIET, SH1FTW)


@dataclass
class ChihirosPump:
    """A dosing pump of a chihiros integration and its entities."""

    device_id: str
    name: str
    model: str
    profile: Profile = THEMICDIET
    # head number (1-based) -> {key: entity_id}; key is the map key, suffixed
    # with the slot for the entities a head has several of
    # ("pump_timer_volume_2")
    heads: dict[int, dict[str, str]] = field(default_factory=dict[int, dict[str, str]])
    # pump-level entities (calibrate button, firmware...) by map key
    common: dict[str, str] = field(default_factory=dict[str, str])

    @property
    def heads_nb(self) -> int:
        return len(self.heads)

    def entity(self, head: int, key: str) -> str | None:
        """Entity id of a head's entity, None when the pump has none."""
        return self.heads.get(head, {}).get(key)

    def has_editor(self, head: int) -> bool:
        """Whether a head has the schedule editor of TheMicDiet's 1.x."""
        return self.entity(head, V1_SCHEDULE_SAVE) is not None

    def slots(self, head: int, key: str) -> list[str]:
        """Entity ids of the slots of a head (timer volumes...), in order."""
        return [entity_id for _slot, entity_id in self.numbered(head, key)]

    def numbered(self, head: int, key: str) -> list[tuple[int, str]]:
        """(slot, entity id) of the slots of a head, in order."""
        found = self.heads.get(head, {})
        prefix = f"{key}_"
        return sorted(
            (int(k[len(prefix) :]), entity_id)
            for k, entity_id in found.items()
            if k.startswith(prefix) and k[len(prefix) :].isdigit()
        )


def _head_key(key: str, suffix: str, taken: dict[str, str]) -> str:
    """Key of a head entity: its map key, with its slot if any.

    The slot is taken from the unique id suffix of the entities a head has
    several of (``timer_2_ml`` -> ``pump_timer_volume_2``).
    """
    slot = _SLOT_RE.search(suffix)
    if slot is not None and key in SLOT_KEYS:
        return f"{key}_{slot.group(1)}"
    if key in taken:
        return f"{key}_{suffix}"
    return key


def _profile(entries: list[er.RegistryEntry]) -> Profile | None:
    """The integration of a device's entities, None when it is no pump."""
    keys = {
        entry.translation_key
        for entry in entries
        if _HEAD_RE.search(entry.unique_id) is not None
    }
    return next((p for p in PROFILES if p.dose_key in keys), None)


def find_pumps(hass: HomeAssistant) -> dict[str, ChihirosPump]:
    """The Chihiros dosing pumps, by device id.

    A device is a dosing pump when one of its heads has a "dose now" button
    (stirrers and lamps have none); its name tells the integration.
    """
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    by_device: dict[str, list[er.RegistryEntry]] = {}
    for entry in list(ent_reg.entities.values()):
        if entry.platform != DOMAIN or entry.device_id is None:
            continue
        if entry.translation_key:
            by_device.setdefault(entry.device_id, []).append(entry)
    pumps: dict[str, ChihirosPump] = {}
    for device_id, entries in by_device.items():
        profile = _profile(entries)
        device = dev_reg.async_get(device_id)
        if profile is None or device is None:
            continue
        pump = ChihirosPump(
            device_id=device.id,
            name=device.name_by_user or device.name or device.id,
            model=str(getattr(device, "model", None) or ""),
            profile=profile,
        )
        for entry in entries:
            key = profile.keys.get(
                str(entry.translation_key), str(entry.translation_key)
            )
            match = _HEAD_RE.search(entry.unique_id)
            if match is None:
                pump.common[key] = entry.entity_id
                continue
            head = pump.heads.setdefault(int(match.group(1)), {})
            head[_head_key(key, match.group(2), head)] = entry.entity_id
        if any(TK_DOSE in head for head in pump.heads.values()):
            pumps[device.id] = pump
    return pumps


# =============================================================================
# Reading the pump
# =============================================================================


def _number(state: State | None) -> float | None:
    """The finite numeric state of an entity, None otherwise."""
    if state is None:
        return None
    try:
        value = float(state.state)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def read_number(hass: HomeAssistant, entity_id: str | None) -> float | None:
    """Numeric state of an entity (None: missing, unknown, unavailable)."""
    return None if entity_id is None else _number(hass.states.get(entity_id))


def read_state(hass: HomeAssistant, entity_id: str | None) -> State | None:
    """State of an entity, None when it has none."""
    return None if entity_id is None else hass.states.get(entity_id)


def dosed_today(hass: HomeAssistant, pump: ChihirosPump, head: int) -> float | None:
    """Volume the pump reports dosed today by a head (mL)."""
    return read_number(hass, pump.entity(head, TK_DOSED_TODAY))


def program_dosed_today(
    hass: HomeAssistant, pump: ChihirosPump, head: int
) -> float | None:
    """Volume a head dosed today by its program (mL): the pump's counter
    without the manual doses of Home Assistant, None when the pump did not
    report it (TheMicDiet's sensor then gives Home Assistant's own count)."""
    state = read_state(hass, pump.entity(head, TK_DOSED_TODAY))
    volume = _number(state)
    if state is None or volume is None:
        return None
    if state.attributes.get("source") == "home_assistant":
        return None
    manual = read_number(hass, pump.entity(head, TK_HA_DOSES)) or 0.0
    return max(0.0, volume - manual)


def liquid(hass: HomeAssistant, pump: ChihirosPump, head: int) -> str | None:
    """What the head doses, as named on the pump's integration."""
    state = read_state(hass, pump.entity(head, TK_LIQUID))
    if state is None or state.state in ("", "unknown", "unavailable"):
        return None
    return state.state


async def _async_call(
    hass: HomeAssistant, domain: str, service: str, data: dict[str, Any]
) -> None:
    """Call a service of the pump's integration or entities, waiting for it."""
    await hass.services.async_call(domain, service, data, blocking=True)


def missing_keys(pump: ChihirosPump) -> list[str]:
    """Keys reeftank uses that a head of the pump lacks (an integration change)."""
    missing: set[str] = set()
    for number, head in pump.heads.items():
        editor = V1_EDITOR if pump.has_editor(number) else ()
        for key in (*pump.profile.used, *editor):
            if key in SLOT_KEYS:
                if not any(k.startswith(f"{key}_") for k in head):
                    missing.add(key)
            elif key not in head:
                missing.add(key)
    return sorted(missing)
