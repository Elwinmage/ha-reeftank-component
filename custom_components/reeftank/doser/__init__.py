"""Third-party dosers reeftank drives: Chihiros dosing pumps.

The pumps stay on their own integration (chihiros), unchanged. Reeftank adds
what the ReefTech dosers have and that integration does not, as entities of
reeftank attached to the pump's device:

- ``doser_heads``: the map of the pump's entities, head by head, which
  ha-reef-card cannot work out by itself (the head is only in the unique ids);
- the assisted dosing of each head (doser/regulation.py), from the tests
  recorded in reeftank;
- the maintenance tasks of each head (doser/maintenance.py).

The manager below finds the pumps in the registries, follows their counters
and calibrations, keeps the state (one store) and offers the dose advice of
the heads to reeftank's water test answers (advice.py).
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, Any, Final

from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
    async_dispatcher_send,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from ..advice import DOSE_ADVISORS
from ..const import (
    DOMAIN,
    SIGNAL_AQUARIUM_ADDED,
    SIGNAL_AQUARIUMS_CHANGED,
    SIGNAL_MONITORING,
)
from . import chihiros
from .chihiros import ChihirosPump
from .maintenance import TASKS, DoserTask
from .regulation import DoseRegulator, HeadState, head_key, parse_when
from .visibility import async_show_regulation

if TYPE_CHECKING:
    from .. import ReefTankData

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION: Final = 1
STORAGE_KEY: Final = "reeftank.dosers"
SAVE_DELAY: Final = 5

# A pump appeared (device id): the platforms add its entities
SIGNAL_DOSER_ADDED: Final = "reeftank_doser_added"
# The map of a pump's entities changed (device id)
SIGNAL_DOSER_UPDATED: Final = "reeftank_doser_updated_{}"
# Name of the advisor (reeftank's own, see advice.py)
ADVISOR: Final = "reeftank"


class DoserStore:
    """State of the heads (regulation) and of their maintenance tasks."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.heads: dict[str, HeadState] = {}
        # "<device_id>:<head>:<task>" -> {"last_reset", "interval", "notify"}
        self.tasks: dict[str, dict[str, Any]] = {}
        # "<device_id>:<head>" -> uid of the supplement (catalog)
        self.supplements: dict[str, str] = {}
        # The assisted dosing entities of the heads not using it were hidden
        # (once: the user may show them again)
        self.regulation_hidden = False
        self._listeners: list[Callable[[], None]] = []

    async def async_load(self) -> None:
        raw = await self._store.async_load() or {}
        self.heads = {
            key: HeadState.from_dict(value)
            for key, value in dict(raw.get("heads") or {}).items()
        }
        self.tasks = {
            key: dict(value)
            for key, value in dict(raw.get("tasks") or {}).items()
            if isinstance(value, dict)
        }
        self.supplements = {
            str(key): str(value)
            for key, value in dict(raw.get("supplements") or {}).items()
            if value
        }
        self.regulation_hidden = bool(raw.get("regulation_hidden"))

    def _data(self) -> dict[str, Any]:
        return {
            "heads": {key: state.as_dict() for key, state in self.heads.items()},
            "tasks": self.tasks,
            "supplements": self.supplements,
            "regulation_hidden": self.regulation_hidden,
        }

    async def async_save(self) -> None:
        await self._store.async_save(self._data())

    @callback
    def async_delay_save(self) -> None:
        self._store.async_delay_save(self._data, SAVE_DELAY)

    def head(self, device_id: str, head: int) -> HeadState:
        """State of a head, created on first use."""
        return self.heads.setdefault(head_key(device_id, head), HeadState())

    # ---- supplements ------------------------------------------------------

    def supplement(self, device_id: str, head: int) -> str | None:
        """uid of the supplement of a head, None when it has none."""
        return self.supplements.get(head_key(device_id, head))

    async def async_set_supplement(
        self, device_id: str, head: int, uid: str | None
    ) -> None:
        key = head_key(device_id, head)
        if uid:
            self.supplements[key] = uid
        else:
            self.supplements.pop(key, None)
        await self._async_changed()

    # ---- maintenance ------------------------------------------------------

    @staticmethod
    def task_key(device_id: str, head: int, task: DoserTask) -> str:
        return f"{device_id}:{head}:{task.key}"

    def _task(self, device_id: str, head: int, task: DoserTask) -> dict[str, Any]:
        return self.tasks.setdefault(self.task_key(device_id, head, task), {})

    def last_reset(self, device_id: str, head: int, task: DoserTask) -> datetime | None:
        return parse_when(self._task(device_id, head, task).get("last_reset"))

    def interval(self, device_id: str, head: int, task: DoserTask) -> int:
        value = self._task(device_id, head, task).get("interval")
        return int(value) if isinstance(value, int) else task.default_days

    def notify_enabled(self, device_id: str, head: int, task: DoserTask) -> bool:
        return bool(self._task(device_id, head, task).get("notify", True))

    async def async_reset(
        self, device_id: str, head: int, task: DoserTask, when: datetime | None = None
    ) -> None:
        stamp = dt_util.as_utc(when or dt_util.utcnow())
        self._task(device_id, head, task)["last_reset"] = stamp.isoformat()
        await self._async_changed()

    async def async_set_interval(
        self, device_id: str, head: int, task: DoserTask, days: int
    ) -> None:
        days = max(task.min_days, min(task.max_days, int(days)))
        self._task(device_id, head, task)["interval"] = days
        await self._async_changed()

    async def async_set_notify(
        self, device_id: str, head: int, task: DoserTask, enabled: bool
    ) -> None:
        self._task(device_id, head, task)["notify"] = enabled
        await self._async_changed()

    async def _async_changed(self) -> None:
        await self.async_save()
        self.notify()

    # ---- listeners --------------------------------------------------------

    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(listener)

        def _remove() -> None:
            self._listeners.remove(listener)

        return _remove

    @callback
    def notify(self) -> None:
        for listener in list(self._listeners):
            listener()


class DoserManager:
    """Finds the pumps, follows them, and holds their regulation."""

    def __init__(self, hass: HomeAssistant, data: ReefTankData) -> None:
        self.hass = hass
        self.data = data
        self.store = DoserStore(hass)
        self.regulator = DoseRegulator(hass, data, self.store)
        self._unsubs: list[Callable[[], None]] = []
        self._watched: set[str] = set()
        # Called once when a first pump appears after start-up (the entry
        # then reloads to set up the dosing catalogs)
        self.on_first_pump: Callable[[], None] | None = None

    @property
    def pumps(self) -> dict[str, ChihirosPump]:
        return self.regulator.pumps

    async def async_load(self) -> None:
        await self.store.async_load()

    @callback
    def async_start(self) -> None:
        """Find the pumps and follow them; offer the dose advice."""
        self._remove_old_entities()
        self._refresh(announce=False)
        self._unsubs.append(
            self.hass.bus.async_listen(
                er.EVENT_ENTITY_REGISTRY_UPDATED, self._on_registry
            )
        )
        self._unsubs.append(
            self.hass.bus.async_listen(EVENT_STATE_CHANGED, self._on_state)
        )
        for aquarium_id in self.data.store.ids():
            self._watch_aquarium(aquarium_id)
        self._unsubs.append(
            async_dispatcher_connect(
                self.hass, SIGNAL_AQUARIUM_ADDED, self._watch_aquarium
            )
        )
        # A pump placed or removed, a volume changed: the heads look again
        self._unsubs.append(
            async_dispatcher_connect(
                self.hass, SIGNAL_AQUARIUMS_CHANGED, self._on_aquariums
            )
        )
        self._register_advisor()
        if not self.store.regulation_hidden:
            for device_id, head in self.regulator.heads():
                mode = self.regulator.head_state(device_id, head).settings.mode
                async_show_regulation(self.hass, device_id, head, mode != "off")
            self.store.regulation_hidden = True
            self.store.async_delay_save()
        for device_id, head in self.regulator.heads():
            self.regulator.refresh_status(device_id, head)
        # The counters and calibrations already known
        for entity_id in list(self._followed()):
            state = self.hass.states.get(entity_id)
            if state is not None:
                self._follow(entity_id, state.state)

    @callback
    def _remove_old_entities(self) -> None:
        """Entities of earlier versions: the supplement was a sensor."""
        ent_reg = er.async_get(self.hass)
        for entry in list(ent_reg.entities.values()):
            if (
                entry.platform == DOMAIN
                and entry.domain == "sensor"
                and entry.unique_id.startswith("doser_")
                and entry.unique_id.endswith("_doser_supplement")
            ):
                ent_reg.async_remove(entry.entity_id)

    @callback
    def async_stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        self._watched.clear()
        advisors = self.hass.data.get(DOSE_ADVISORS)
        if isinstance(advisors, dict):
            advisors.pop(ADVISOR, None)

    # ---- pumps -------------------------------------------------------------

    @callback
    def _refresh(self, announce: bool = True) -> None:
        """Map the pumps again; announce the new ones and the changed maps."""
        found = chihiros.find_pumps(self.hass)
        known = self.regulator.pumps
        self.regulator.pumps = found
        for device_id, pump in found.items():
            old = known.get(device_id)
            if old is None:
                _LOGGER.info(
                    "Chihiros dosing pump %s found: heads %s",
                    pump.name,
                    ", ".join(str(head) for head in sorted(pump.heads)),
                )
                missing = chihiros.missing_keys(pump)
                if missing:
                    _LOGGER.warning(
                        "%s: entities of the chihiros integration not found: %s",
                        pump.name,
                        ", ".join(missing),
                    )
                if announce:
                    async_dispatcher_send(self.hass, SIGNAL_DOSER_ADDED, device_id)
                    if not known and self.on_first_pump is not None:
                        first, self.on_first_pump = self.on_first_pump, None
                        first()
            elif (old.heads, old.common) != (pump.heads, pump.common):
                # New heads get their entities, the others their new map
                async_dispatcher_send(self.hass, SIGNAL_DOSER_ADDED, device_id)
                async_dispatcher_send(self.hass, SIGNAL_DOSER_UPDATED.format(device_id))

    @callback
    def _on_registry(self, event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        if event.data.get("action") == "update" and "entity_id" not in event.data.get(
            "changes", {}
        ):
            # Only a renamed entity changes the map
            return
        self._refresh()

    # ---- counters and calibrations ------------------------------------------

    def _followed(self) -> dict[str, tuple[str, int, str]]:
        """Entities whose changes matter: entity_id -> (device, head, key)."""
        out: dict[str, tuple[str, int, str]] = {}
        for device_id, pump in self.pumps.items():
            for head, entities in pump.heads.items():
                for key in (
                    chihiros.TK_DOSED_TODAY,
                    chihiros.TK_HA_DOSES,
                    chihiros.TK_LAST_CALIBRATION,
                    chihiros.TK_LIQUID,
                ):
                    entity_id = entities.get(key)
                    if entity_id:
                        out[entity_id] = (device_id, head, key)
        return out

    @callback
    def _on_state(self, event: Event[EventStateChangedData]) -> None:
        new_state = event.data["new_state"]
        if new_state is None:
            return
        self._follow(event.data["entity_id"], new_state.state)

    @callback
    def _follow(self, entity_id: str, value: str) -> None:
        followed = self._followed().get(entity_id)
        if followed is None:
            return
        device_id, head, key = followed
        if key == chihiros.TK_LIQUID:
            # The bottle of the head is drawn from its name
            self.store.notify()
            return
        if key == chihiros.TK_HA_DOSES:
            self.regulator.observe(device_id, head)
            return
        if key == chihiros.TK_DOSED_TODAY:
            self.regulator.observe(device_id, head)
            try:
                volume = float(value)
            except ValueError:
                return
            self.regulator.log_dosed(device_id, head, dt_util.now(), volume)
            return
        calibrated = parse_when(value)
        if calibrated is None:
            return
        for task in TASKS:
            if not task.follows_calibration:
                continue
            last = self.store.last_reset(device_id, head, task)
            if last is None or calibrated > last:
                self.hass.async_create_task(
                    self.store.async_reset(device_id, head, task, calibrated)
                )

    # ---- tests ---------------------------------------------------------------

    @callback
    def _watch_aquarium(self, aquarium_id: str) -> None:
        if aquarium_id in self._watched:
            return
        self._watched.add(aquarium_id)

        @callback
        def _changed() -> None:
            self.regulator.async_tests_changed(aquarium_id)

        self._unsubs.append(
            async_dispatcher_connect(
                self.hass, SIGNAL_MONITORING.format(aquarium_id), _changed
            )
        )

    @callback
    def _on_aquariums(self) -> None:
        self.regulator.async_review()
        self.store.notify()

    # ---- advice ----------------------------------------------------------------

    @callback
    def _register_advisor(self) -> None:
        """Offer the advice of the heads like the ReefTech dosers do."""
        self.hass.data.setdefault(DOSE_ADVISORS, {})[ADVISOR] = {
            "advise": self.regulator.async_advise,
            "apply": self.regulator.async_apply_advice,
        }
