"""Entities reeftank adds to the third-party dosers (on the pump's device).

Per pump:

- sensor  doser_heads                the map of the pump's entities, by head

Per head (attribute ``channel``: the head number, as on the Reefdoser EVO,
which is how ha-reef-card puts them on their head):

- select  doser_supplement           the supplement it doses (catalog)
- sensor  doser_schedule             its program (schedule.py)

and, under the translation keys of the ReefDose regulation, so the card's
ReefDose dialogs serve as is:

- select  regulation_mode / regulation_parameter / regulation_test_kit
- number  regulation_target, _potency, _tolerance, _tank_volume,
          _max_change, _correction_days, _measurement, _reagent,
          _reagent_left
- button  regulation_record / regulation_apply / regulation_dismiss
- sensor  regulation_status, _proposed_dose, _consumption,
          _last_measurement, _tank_volume_used

and, per maintenance task, the four entities of the maintenance contract
(button, interval number, notify switch, last date).
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import date, datetime, time
from typing import Any

from homeassistant.components.button import ButtonEntity
from homeassistant.components.date import DateEntity
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.components.select import SelectEntity
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTime, UnitOfVolume
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify

from ..catalog_tables import MANUAL, PARAMETERS, WATER_TESTS, test_options
from ..const import TEST_DECIMALS, TEST_UNITS
from . import SIGNAL_DOSER_ADDED, SIGNAL_DOSER_UPDATED, DoserManager, chihiros, schedule
from .chihiros import (
    TK_CONTAINER_SIZE,
    TK_LIQUID,
    ChihirosPump,
    liquid,
    missing_keys,
)
from .maintenance import DAYS_PER_UNIT, TASKS, DoserTask, task_attributes
from .regulation import (
    MODES,
    SETTING_BOUNDS,
    STATUSES,
    DoseRegulator,
    HeadState,
    assisted_parameters,
    reeftank_factor,
)
from .supplements import (
    NO_SUPPLEMENT,
    NO_SUPPLEMENT_UID,
    supplement_by_fullname,
    supplement_by_uid,
    supplements,
    unknown_supplement,
)
from .visibility import hidden_when_off

_LOGGER = logging.getLogger(__name__)

# Results and dose changes listed in the attributes (card chart)
HISTORY_SHOWN = 60
# Syringe of the titration kits (mL)
SYRINGE_ML = 1.0


class DoserEntity(Entity):
    """An entity of reeftank on a third-party pump's device."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self, manager: DoserManager, pump: ChihirosPump, head: int | None, key: str
    ) -> None:
        self._manager = manager
        self._device_id = pump.device_id
        self._head = head or 0
        self._key = key
        self._attr_translation_key = key
        where = "" if head is None else f"_{head}"
        self._attr_unique_id = f"doser_{pump.device_id}{where}_{key}"
        if head is not None:
            self._attr_translation_placeholders = {"head": str(head)}
        # On the pump's own device (the chihiros integration's)
        self.device_entry = dr.async_get(manager.hass).async_get(pump.device_id)

    @property
    def pump(self) -> ChihirosPump | None:
        return self._manager.pumps.get(self._device_id)

    @property
    def available(self) -> bool:  # type: ignore[override]
        pump = self.pump
        return pump is not None and (self._head == 0 or self._head in pump.heads)

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self._manager.store.async_add_listener(self._on_change))
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, SIGNAL_DOSER_UPDATED.format(self._device_id), self._on_change
            )
        )

    @callback
    def _on_change(self) -> None:
        self.async_write_ha_state()

    def _extra_attributes(self) -> dict[str, Any]:
        return {}

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:  # type: ignore[override]
        attributes = self._extra_attributes()
        if self._head:
            attributes = {"channel": self._head, **attributes}
        return attributes or None


class DoserHeadsSensor(DoserEntity, SensorEntity):  # type: ignore[misc]
    """Number of heads; the map of the pump's entities in the attributes."""

    _attr_icon = "mdi:format-list-numbered"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, manager: DoserManager, pump: ChihirosPump) -> None:
        super().__init__(manager, pump, None, "doser_heads")

    @property
    def native_value(self) -> int | None:  # type: ignore[override]
        pump = self.pump
        return None if pump is None else pump.heads_nb

    def _extra_attributes(self) -> dict[str, Any]:
        pump = self.pump
        if pump is None:
            return {}
        return {
            "integration": "chihiros",
            "model": pump.model,
            "aquarium": self._manager.regulator.aquarium_of(self._device_id),
            "heads": {
                str(head): dict(keys) for head, keys in sorted(pump.heads.items())
            },
            "common": dict(pump.common),
            "missing": missing_keys(pump),
        }


class DoserSupplementSelect(DoserEntity, SelectEntity):  # type: ignore[misc]
    """Supplement a head doses, chosen in the catalog.

    The options are the full names of the supplements section of
    reeftech-catalog ("Brand - Name"), plus ``none`` for an empty head. The
    ``supplement`` attribute describes the choice the way the redsea
    integration does for a ReefDose head, which the card draws as is. A head
    with no supplement but a name in its integration (TheMicDiet's text) is
    drawn from that name, as a supplement of no catalog.

    Choosing a supplement sets the container size of the head (its
    integration's) to the largest bottle it is sold in, and its name; and,
    while its assisted dosing is off, the parameter it raises.
    """

    _attr_icon = "mdi:bottle-tonic-outline"

    def __init__(self, manager: DoserManager, pump: ChihirosPump, head: int) -> None:
        super().__init__(manager, pump, head, "doser_supplement")

    def _uid(self) -> str | None:
        return self._manager.store.supplement(self._device_id, self._head)

    def _supplement(self) -> dict[str, Any]:
        uid = self._uid()
        if uid == NO_SUPPLEMENT_UID:
            # Emptied on purpose: the name the integration may still keep
            # is not a supplement any more
            return _empty_head(self._head)
        if uid:
            return supplement_by_uid(self.hass, uid) or unknown_supplement(uid)
        pump = self.pump
        name = None if pump is None else liquid(self.hass, pump, self._head)
        if name is None:
            return _empty_head(self._head)
        return {
            "uid": f"chihiros-{slugify(name)}",
            "name": name,
            "fullname": name,
            "display_name": name,
            "short_name": name[:8],
            "brand_name": "",
            "is_name_editable": True,
        }

    @property
    def options(self) -> list[str]:  # type: ignore[override]
        names = [s["fullname"] for s in supplements(self.hass)]
        current = self.current_option
        if current not in (None, NO_SUPPLEMENT) and current not in names:
            names.append(current)
        return [NO_SUPPLEMENT, *names]

    @property
    def current_option(self) -> str | None:  # type: ignore[override]
        if self._uid() in (None, NO_SUPPLEMENT_UID):
            return NO_SUPPLEMENT
        return self._supplement()["fullname"]

    def _extra_attributes(self) -> dict[str, Any]:
        return {"supplement": self._supplement()}

    async def async_select_option(self, option: str) -> None:
        store = self._manager.store
        if option == NO_SUPPLEMENT:
            # Kept as "emptied", not forgotten: without a supplement chosen,
            # the head is named after its integration's liquid
            await store.async_set_supplement(
                self._device_id, self._head, NO_SUPPLEMENT_UID
            )
            pump = self.pump
            if pump is not None:
                await async_undress_head(self.hass, pump, self._head)
            return
        supplement = supplement_by_fullname(self.hass, option)
        if supplement is None:
            raise HomeAssistantError(f"Unknown supplement: {option}")
        changed = supplement["uid"] != self._uid()
        await store.async_set_supplement(self._device_id, self._head, supplement["uid"])
        if changed:
            await self._manager.regulator.async_supplement_changed(
                self._device_id, self._head
            )
        pump = self.pump
        if pump is not None:
            await async_dress_head(self.hass, pump, self._head, supplement)


def _empty_head(head: int) -> dict[str, Any]:
    """The supplement attribute of a head without supplement."""
    return {"uid": NO_SUPPLEMENT_UID, "name": "", "short_name": str(head)}


async def async_undress_head(
    hass: HomeAssistant, pump: ChihirosPump, head: int
) -> None:
    """Clear the name of the liquid the head's integration keeps; best effort."""
    entity_id = pump.entity(head, TK_LIQUID)
    if entity_id is None:
        return
    try:
        await chihiros._async_call(
            hass, "text", "set_value", {"entity_id": entity_id, "value": ""}
        )
    except HomeAssistantError as err:
        _LOGGER.warning("%s: head %s: %s refused: %s", pump.name, head, entity_id, err)


async def async_dress_head(
    hass: HomeAssistant, pump: ChihirosPump, head: int, supplement: dict[str, Any]
) -> None:
    """Give the head's integration the bottle and the name of a supplement.

    Best effort: the supplement is reeftank's; an integration refusing a
    value (a name too long, a size out of range) leaves its own as it was.
    """
    size = max(supplement.get("sizes") or [], default=0)
    writes: list[tuple[str, str, str | None, dict[str, Any]]] = [
        ("number", "set_value", pump.entity(head, TK_CONTAINER_SIZE), {"value": size}),
        (
            "text",
            "set_value",
            pump.entity(head, TK_LIQUID),
            {"value": str(supplement.get("name") or "")[:32]},
        ),
    ]
    for domain, service, entity_id, data in writes:
        if entity_id is None or (domain == "number" and not size):
            continue
        try:
            await chihiros._async_call(
                hass, domain, service, {"entity_id": entity_id, **data}
            )
        except HomeAssistantError as err:
            _LOGGER.warning(
                "%s: head %s: %s refused: %s", pump.name, head, entity_id, err
            )


class DoserScheduleSensor(DoserEntity, SensorEntity):  # type: ignore[misc]
    """Program of a head, in the shape of a ReefDose schedule (schedule.py).

    The state is its type (``none`` without program, ``external`` when the
    head runs one Home Assistant did not send); the attributes hold the
    ``schedule``, whether it runs (``enabled``), what the head's integration
    can program (``capabilities``) and, for an ``external`` one, what it looks
    like (``observed``, None before a whole day was seen). It is sent with
    the ``reeftank.doser_schedule`` service.
    """

    _attr_icon = "mdi:calendar-clock"

    def __init__(
        self,
        manager: DoserManager,
        pump: ChihirosPump,
        head: int,
        key: str = "doser_schedule",
    ) -> None:
        super().__init__(manager, pump, head, key)
        self._unsub_states: Callable[[], None] | None = None

    @property
    def native_value(self) -> str:  # type: ignore[override]
        pump = self.pump
        kind = (
            None if pump is None else schedule.read(self.hass, pump, self._head)["type"]
        )
        if kind:
            return kind
        external = self._manager.regulator.external(self._device_id, self._head)
        return "external" if external else "none"

    def _extra_attributes(self) -> dict[str, Any]:
        pump = self.pump
        if pump is None:
            return {}
        regulator = self._manager.regulator
        return {
            "integration": pump.profile.name,
            "enabled": schedule.running(self.hass, pump, self._head),
            "schedule": schedule.read(self.hass, pump, self._head),
            "capabilities": schedule.capabilities(pump, self._head),
            "external": regulator.external(self._device_id, self._head),
            "observed": regulator.observed_program(self._device_id, self._head),
        }

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self._follow_head()
        self.async_on_remove(self._stop_following)

    @callback
    def _on_change(self) -> None:
        # The map changed: follow the entities of the head as they are now
        self._follow_head()
        super()._on_change()

    @callback
    def _follow_head(self) -> None:
        self._stop_following()
        pump = self.pump
        entity_ids = sorted((pump.heads.get(self._head) or {}).values()) if pump else []
        if entity_ids:
            self._unsub_states = async_track_state_change_event(
                self.hass, entity_ids, self._on_head_state
            )

    @callback
    def _stop_following(self) -> None:
        if self._unsub_states is not None:
            self._unsub_states()
            self._unsub_states = None

    @callback
    def _on_head_state(self, _event: Any) -> None:
        self.async_write_ha_state()


class DailyDoseSensor(DoserScheduleSensor):
    """Daily dose of the program of a head (mL), whatever its integration:
    the one sent, else the one observed (unknown before a whole day)."""

    _attr_icon = "mdi:cup-water"
    _attr_native_unit_of_measurement = UnitOfVolume.MILLILITERS
    _attr_suggested_display_precision = 1

    def __init__(self, manager: DoserManager, pump: ChihirosPump, head: int) -> None:
        super().__init__(manager, pump, head, "doser_daily_dose")

    @property
    def native_value(self) -> float | None:  # type: ignore[override]
        return self._manager.regulator.daily_dose(self._device_id, self._head)

    def _extra_attributes(self) -> dict[str, Any]:
        external = self._manager.regulator.external(self._device_id, self._head)
        return {"estimated": external}


# =============================================================================
# Regulation
# =============================================================================


class RegulationEntity(DoserEntity):
    """An entity of the regulation of one head."""

    _attr_entity_category = EntityCategory.CONFIG

    @property
    def regulator(self) -> DoseRegulator:
        return self._manager.regulator

    @property
    def entity_registry_visible_default(self) -> bool:  # type: ignore[override]
        """Hidden while the assisted dosing is off (visibility.py)."""
        return self.state_data.settings.mode != "off" or not hidden_when_off(self._key)

    @property
    def state_data(self) -> HeadState:
        return self.regulator.head_state(self._device_id, self._head)

    async def _async_set(self, key: str, value: Any) -> None:
        try:
            await self.regulator.async_set(self._device_id, self._head, key, value)
        except ValueError as err:
            raise HomeAssistantError(str(err)) from err


class RegulationSelect(RegulationEntity, SelectEntity):  # type: ignore[misc]
    """Mode or parameter of the regulation."""

    def __init__(
        self,
        manager: DoserManager,
        pump: ChihirosPump,
        head: int,
        key: str,
        setting: str,
        options: Callable[[], list[str]],
    ) -> None:
        super().__init__(manager, pump, head, key)
        self._setting = setting
        self._options = options

    @property
    def options(self) -> list[str]:  # type: ignore[override]
        """A value set before the catalog changed stays shown."""
        offered = self._options()
        current = str(self.current_option)
        return offered if current in offered else [*offered, current]

    @property
    def current_option(self) -> str | None:  # type: ignore[override]
        return str(getattr(self.state_data.settings, self._setting))

    async def async_select_option(self, option: str) -> None:
        await self._async_set(self._setting, option)


class RegulationModeSelect(RegulationSelect):
    """Regulation mode, the entry point of the feature (not a config)."""

    _attr_entity_category = None
    _attr_icon = "mdi:auto-mode"


class TestKitSelect(RegulationEntity, SelectEntity):  # type: ignore[misc]
    """Water test (catalog) the result is read with (``manual``: typed in).

    The options are the names of the products; a test whose table was not
    checked is marked with a warning sign (``verified: false``).
    """

    _attr_entity_category = None
    _attr_icon = "mdi:eyedropper"

    def __init__(self, manager: DoserManager, pump: ChihirosPump, head: int) -> None:
        super().__init__(manager, pump, head, "regulation_test_kit")

    def _label(self, test_id: str) -> str:
        test = WATER_TESTS[test_id]
        return test.label if test.verified else f"{test.label} ⚠"

    def _labels(self) -> dict[str, str]:
        return {
            self._label(test_id): test_id
            for test_id in test_options(self.state_data.settings.parameter)
            if test_id != MANUAL
        }

    @property
    def options(self) -> list[str]:  # type: ignore[override]
        options = [MANUAL, *self._labels()]
        current = str(self.current_option)
        return options if current in options else [*options, current]

    @property
    def current_option(self) -> str | None:  # type: ignore[override]
        current = self.state_data.settings.test_kit
        return self._label(current) if current in WATER_TESTS else current

    def _extra_attributes(self) -> dict[str, Any]:
        test = WATER_TESTS.get(self.state_data.settings.test_kit)
        if test is None:
            return {}
        low, high = test.amounts()
        return {
            "test_id": test.id,
            "brand": test.brand,
            "name": test.name,
            "verified": test.verified,
            "amount_unit": test.amount_unit,
            "amount_min": low,
            "amount_max": high,
            "image": test.image,
            "thumb": test.thumb,
        }

    async def async_select_option(self, option: str) -> None:
        await self._async_set("test_kit", self._labels().get(option, option))


class RegulationNumber(RegulationEntity, NumberEntity):  # type: ignore[misc]
    """A numeric setting of the regulation."""

    _attr_mode = NumberMode.BOX

    def __init__(
        self,
        manager: DoserManager,
        pump: ChihirosPump,
        head: int,
        key: str,
        setting: str,
        step: float,
        unit: str | None = None,
        icon: str = "mdi:tune-vertical",
    ) -> None:
        super().__init__(manager, pump, head, key)
        self._setting = setting
        self._attr_native_min_value, self._attr_native_max_value = SETTING_BOUNDS[
            setting
        ]
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon

    @property
    def native_value(self) -> float:  # type: ignore[override]
        return float(getattr(self.state_data.settings, self._setting))

    async def async_set_native_value(self, value: float) -> None:
        await self._async_set(self._setting, value)


class ParameterNumber(RegulationNumber):
    """Setting expressed in the unit of the regulated parameter."""

    def __init__(self, *args: Any, per: str = "", **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._per = per

    @property
    def native_unit_of_measurement(self) -> str | None:  # type: ignore[override]
        return PARAMETERS[self.state_data.settings.parameter].unit + self._per

    @property
    def native_step(self) -> float:  # type: ignore[override]
        return PARAMETERS[self.state_data.settings.parameter].step


class PotencyNumber(ParameterNumber):
    """Potency of the supplement, to its own step (0.001)."""

    @property
    def native_step(self) -> float:  # type: ignore[override]
        return float(self._attr_native_step or 0.001)


class MeasurementNumber(ParameterNumber):
    """Test result typed in before pressing "record" (not a config)."""

    _attr_entity_category = None


class ReagentNumber(RegulationNumber):
    """Reagent used by the water test (not a config): unavailable while the
    result is typed in; unit and largest amount from the test's table."""

    _attr_entity_category = None

    def _test(self) -> Any:
        return WATER_TESTS.get(self.state_data.settings.test_kit)

    @property
    def available(self) -> bool:  # type: ignore[override]
        return super().available and self.state_data.settings.test_kit != MANUAL

    @property
    def native_unit_of_measurement(self) -> str | None:  # type: ignore[override]
        test = self._test()
        return "drops" if test is not None and test.amount_unit == "drops" else "mL"

    @property
    def native_max_value(self) -> float:  # type: ignore[override]
        test = self._test()
        return (
            test.amounts()[1] if test is not None else SETTING_BOUNDS["reagent_ml"][1]
        )


class ReagentLeftNumber(ReagentNumber):
    """The same reading, seen from the other side: what is left in the 1 mL
    syringe once the colour has changed, as its graduations show it. Nothing of
    its own is stored: it writes the reagent used, so both numbers always agree.

    Unavailable for a test counted in drops, or using more than one syringe.
    """

    @property
    def available(self) -> bool:  # type: ignore[override]
        test = self._test()
        return (
            super().available
            and test is not None
            and test.amount_unit == "ml"
            and test.amounts()[1] <= SYRINGE_ML
        )

    @property
    def native_min_value(self) -> float:  # type: ignore[override]
        return max(0.0, round(SYRINGE_ML - super().native_max_value, 3))

    @property
    def native_max_value(self) -> float:  # type: ignore[override]
        test = self._test()
        low = test.amounts()[0] if test is not None else 0.0
        return round(SYRINGE_ML - low, 3)

    @property
    def native_value(self) -> float:  # type: ignore[override]
        # Rounded: 1 - 0.65 is 0.35, not 0.35000000000000003
        return round(SYRINGE_ML - super().native_value, 3)

    async def async_set_native_value(self, value: float) -> None:
        await super().async_set_native_value(round(SYRINGE_ML - value, 3))


class TankVolumeNumber(RegulationNumber):
    """Water volume set by the user; 0 to take the aquarium's."""

    def _extra_attributes(self) -> dict[str, Any]:
        volume, source = self.regulator.volume(self._device_id, self._head)
        return {"volume_used": volume, "volume_source": source}


class RegulationButton(RegulationEntity, ButtonEntity):  # type: ignore[misc]
    """Record a test result, apply or dismiss the proposed dose."""

    _attr_entity_category = None

    def __init__(
        self, manager: DoserManager, pump: ChihirosPump, head: int, key: str, icon: str
    ) -> None:
        super().__init__(manager, pump, head, key)
        self._attr_icon = icon

    async def async_press(self) -> None:
        regulator = self.regulator
        try:
            if self._key == "regulation_record":
                await regulator.async_record(self._device_id, self._head)
            elif self._key == "regulation_apply":
                await regulator.async_apply(self._device_id, self._head)
            else:
                await regulator.async_dismiss(self._device_id, self._head)
        except ValueError as err:
            raise HomeAssistantError(str(err)) from err


Reader = Callable[[DoseRegulator, str, int], Any]


class RegulationSensor(RegulationEntity, SensorEntity):  # type: ignore[misc]
    """Result of the regulation."""

    _attr_entity_category = None

    def __init__(
        self,
        manager: DoserManager,
        pump: ChihirosPump,
        head: int,
        key: str,
        icon: str,
        value: Reader,
        unit: Reader | None = None,
        attributes: Reader | None = None,
        state_class: SensorStateClass | None = None,
        precision: int | None = None,
    ) -> None:
        super().__init__(manager, pump, head, key)
        self._attr_icon = icon
        self._value = value
        self._unit = unit
        self._attributes = attributes
        self._attr_state_class = state_class
        self._attr_suggested_display_precision = precision

    @property
    def native_value(self) -> Any:  # type: ignore[override]
        return self._value(self.regulator, self._device_id, self._head)

    @property
    def native_unit_of_measurement(self) -> str | None:  # type: ignore[override]
        if self._unit is None:
            return None
        return self._unit(self.regulator, self._device_id, self._head)

    def _extra_attributes(self) -> dict[str, Any]:
        if self._attributes is None:
            return {}
        return self._attributes(self.regulator, self._device_id, self._head)


class StatusSensor(RegulationSensor):
    """State of the regulation (translated enum)."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(STATUSES)

    def __init__(self, manager: DoserManager, pump: ChihirosPump, head: int) -> None:
        super().__init__(
            manager,
            pump,
            head,
            "regulation_status",
            "mdi:state-machine",
            lambda r, d, h: r.head_state(d, h).status,
            attributes=_status_attributes,
        )


def _status_attributes(
    regulator: DoseRegulator, device_id: str, head: int
) -> dict[str, Any]:
    state = regulator.head_state(device_id, head)
    settings = state.settings
    return {
        "mode": settings.mode,
        "parameter": settings.parameter,
        "unit": PARAMETERS[settings.parameter].unit,
        "target": settings.target,
        **state.details,
    }


def _proposed(regulator: DoseRegulator, device_id: str, head: int) -> float | None:
    proposal = regulator.head_state(device_id, head).proposal
    return proposal.dose if proposal else None


def _proposal_attributes(
    regulator: DoseRegulator, device_id: str, head: int
) -> dict[str, Any]:
    proposal = regulator.head_state(device_id, head).proposal
    out = proposal.as_dict() if proposal else {}
    out.pop("dose", None)
    out["current_dose"] = regulator.current_dose(device_id, head)
    return out


def _consumption(regulator: DoseRegulator, device_id: str, head: int) -> float | None:
    last: dict[str, Any] = (
        regulator.head_state(device_id, head).details.get("last_proposal") or {}
    )
    value = last.get("consumption")
    return value if isinstance(value, (int, float)) else None


def _unit(regulator: DoseRegulator, device_id: str, head: int) -> str:
    return PARAMETERS[regulator.head_state(device_id, head).settings.parameter].unit


def _reeftank_unit(regulator: DoseRegulator, device_id: str, head: int) -> str:
    return TEST_UNITS[regulator.head_state(device_id, head).settings.parameter]


def _last_measurement(
    regulator: DoseRegulator, device_id: str, head: int
) -> float | None:
    """Latest result, in reeftank's unit (the one the history is edited in)."""
    parameter = regulator.head_state(device_id, head).settings.parameter
    value = regulator.measured_value(device_id, head)[0]
    if value is None:
        return None
    return round(value / reeftank_factor(parameter), TEST_DECIMALS[parameter])


def _history(regulator: DoseRegulator, device_id: str, head: int) -> dict[str, Any]:
    """Results (reeftank's unit) and dose changes, for the card's chart and
    test history. ``aquarium`` and ``reef_parameter`` send the corrections
    to reeftank, where the results live."""
    state = regulator.head_state(device_id, head)
    parameter = state.settings.parameter
    factor = reeftank_factor(parameter)
    series = regulator.series(device_id, head)
    last = series[-1] if series else None
    return {
        "aquarium": regulator.aquarium_of(device_id),
        "reef_parameter": parameter,
        "measured_at": last.at.isoformat() if last else None,
        "source": "reeftank" if last else None,
        "suspect": bool(last and last.suspect),
        "measurements": [
            {
                **m.as_dict(),
                "value": round(m.value / factor, TEST_DECIMALS[parameter]),
            }
            for m in series[-HISTORY_SHOWN:]
        ],
        "dose_changes": state.history[-HISTORY_SHOWN:],
        "daily_volumes": [
            {"date": day, "volume": round(state.daily[day], 1)}
            for day in sorted(state.daily)[-HISTORY_SHOWN:]
        ],
    }


def _volume_used(regulator: DoseRegulator, device_id: str, head: int) -> float | None:
    return regulator.volume(device_id, head)[0]


def _volume_source(
    regulator: DoseRegulator, device_id: str, head: int
) -> dict[str, Any]:
    return {"source": regulator.volume(device_id, head)[1]}


# =============================================================================
# Maintenance
# =============================================================================


class TaskEntity(DoserEntity):
    """An entity of one maintenance task of a head."""

    def __init__(
        self,
        manager: DoserManager,
        pump: ChihirosPump,
        head: int,
        task: DoserTask,
        suffix: str = "",
    ) -> None:
        super().__init__(manager, pump, head, f"{task.translation_key}{suffix}")
        self._task = task
        self._role = f"{task.role(head)}{suffix}"

    def _extra_attributes(self) -> dict[str, Any]:
        return {"reef_role": self._role}

    @property
    def _store_args(self) -> tuple[str, int, DoserTask]:
        return (self._device_id, self._head, self._task)


class TaskButton(TaskEntity, ButtonEntity):  # type: ignore[misc]
    """Stamps "done now"; carries every value of the task as attributes."""

    def __init__(
        self, manager: DoserManager, pump: ChihirosPump, head: int, task: DoserTask
    ) -> None:
        super().__init__(manager, pump, head, task)
        self._attr_icon = task.icon

    def _extra_attributes(self) -> dict[str, Any]:
        store = self._manager.store
        return task_attributes(
            self._task,
            self._head,
            store.last_reset(*self._store_args),
            store.interval(*self._store_args),
            store.notify_enabled(*self._store_args),
        )

    async def async_press(self) -> None:
        await self._manager.store.async_reset(*self._store_args)


class TaskIntervalNumber(TaskEntity, NumberEntity):  # type: ignore[misc]
    """Interval of a task, in its display unit (stored in days)."""

    _attr_icon = "mdi:calendar-range"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.SLIDER
    _attr_native_step = 1.0

    def __init__(
        self, manager: DoserManager, pump: ChihirosPump, head: int, task: DoserTask
    ) -> None:
        super().__init__(manager, pump, head, task, f"_interval_{task.unit}")
        self._factor = DAYS_PER_UNIT[task.unit]
        self._attr_native_min_value = float(task.min_days // self._factor)
        self._attr_native_max_value = float(task.max_days // self._factor)

    @property
    def native_value(self) -> float:  # type: ignore[override]
        return float(self._manager.store.interval(*self._store_args) // self._factor)

    async def async_set_native_value(self, value: float) -> None:
        await self._manager.store.async_set_interval(
            *self._store_args, round(value) * self._factor
        )


class TaskNotifySwitch(TaskEntity, SwitchEntity):  # type: ignore[misc]
    """Alerts of a task on or off (mirrored in the button's ``notify``)."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, manager: DoserManager, pump: ChihirosPump, head: int, task: DoserTask
    ) -> None:
        super().__init__(manager, pump, head, task, "_notify")

    @property
    def is_on(self) -> bool:  # type: ignore[override]
        return self._manager.store.notify_enabled(*self._store_args)

    @property
    def icon(self) -> str:  # type: ignore[override]
        return "mdi:bell-ring" if self.is_on else "mdi:bell-off"

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._manager.store.async_set_notify(*self._store_args, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._manager.store.async_set_notify(*self._store_args, False)


class TaskLastResetDate(TaskEntity, DateEntity):  # type: ignore[misc]
    """Last time a task was done, as a date (set to back-date it)."""

    _attr_icon = "mdi:calendar-check"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, manager: DoserManager, pump: ChihirosPump, head: int, task: DoserTask
    ) -> None:
        super().__init__(manager, pump, head, task, "_last_reset")

    @property
    def native_value(self) -> date | None:  # type: ignore[override]
        stamp = self._manager.store.last_reset(*self._store_args)
        return None if stamp is None else dt_util.as_local(stamp).date()

    async def async_set_value(self, value: date) -> None:
        midnight = datetime.combine(value, time.min, dt_util.get_default_time_zone())
        await self._manager.store.async_reset(*self._store_args, midnight)


# =============================================================================
# Builder
# =============================================================================


def _head_entities(
    manager: DoserManager, pump: ChihirosPump, head: int, platform: str
) -> list[Entity]:
    args = (manager, pump, head)
    if platform == "select":
        return [
            RegulationModeSelect(*args, "regulation_mode", "mode", lambda: list(MODES)),
            RegulationSelect(
                *args, "regulation_parameter", "parameter", assisted_parameters
            ),
            TestKitSelect(*args),
            DoserSupplementSelect(*args),
        ]
    if platform == "number":
        return [
            ParameterNumber(
                *args, "regulation_target", "target", 0.01, icon="mdi:target"
            ),
            PotencyNumber(
                *args,
                "regulation_potency",
                "potency",
                0.001,
                icon="mdi:flask",
                per="/mL/100L",
            ),
            ParameterNumber(
                *args,
                "regulation_tolerance",
                "tolerance",
                0.01,
                icon="mdi:plus-minus-variant",
            ),
            TankVolumeNumber(
                *args,
                "regulation_tank_volume",
                "tank_volume",
                1,
                UnitOfVolume.LITERS,
                "mdi:fishbowl-outline",
            ),
            RegulationNumber(
                *args,
                "regulation_max_change",
                "max_change_pct",
                1,
                PERCENTAGE,
                "mdi:arrow-expand-vertical",
            ),
            RegulationNumber(
                *args,
                "regulation_correction_days",
                "correction_days",
                1,
                UnitOfTime.DAYS,
                "mdi:calendar-range",
            ),
            MeasurementNumber(
                *args,
                "regulation_measurement",
                "measurement",
                0.01,
                icon="mdi:test-tube",
            ),
            ReagentNumber(
                *args,
                "regulation_reagent",
                "reagent_ml",
                0.01,
                UnitOfVolume.MILLILITERS,
                "mdi:eyedropper-variant",
            ),
            ReagentLeftNumber(
                *args,
                "regulation_reagent_left",
                "reagent_ml",
                0.01,
                UnitOfVolume.MILLILITERS,
                "mdi:needle",
            ),
            *(TaskIntervalNumber(*args, task) for task in TASKS),
        ]
    if platform == "button":
        return [
            RegulationButton(*args, "regulation_record", "mdi:clipboard-check"),
            RegulationButton(*args, "regulation_apply", "mdi:check-bold"),
            RegulationButton(*args, "regulation_dismiss", "mdi:close-thick"),
            *(TaskButton(*args, task) for task in TASKS),
        ]
    if platform == "switch":
        return [TaskNotifySwitch(*args, task) for task in TASKS]
    if platform == "date":
        return [TaskLastResetDate(*args, task) for task in TASKS]
    if platform == "sensor":
        return [
            DoserScheduleSensor(*args),
            DailyDoseSensor(*args),
            StatusSensor(*args),
            RegulationSensor(
                *args,
                "regulation_proposed_dose",
                "mdi:cup-water",
                _proposed,
                lambda r, d, h: UnitOfVolume.MILLILITERS,
                _proposal_attributes,
                precision=1,
            ),
            RegulationSensor(
                *args,
                "regulation_consumption",
                "mdi:trending-down",
                _consumption,
                lambda r, d, h: _unit(r, d, h) + "/d",
                precision=3,
            ),
            RegulationSensor(
                *args,
                "regulation_last_measurement",
                "mdi:test-tube",
                _last_measurement,
                _reeftank_unit,
                _history,
                state_class=SensorStateClass.MEASUREMENT,
            ),
            RegulationSensor(
                *args,
                "regulation_tank_volume_used",
                "mdi:fishbowl-outline",
                _volume_used,
                lambda r, d, h: UnitOfVolume.LITERS,
                _volume_source,
            ),
        ]
    return []


def doser_entities(
    manager: DoserManager, pump: ChihirosPump, platform: str
) -> list[Entity]:
    """Entities of a platform for a pump (its map sensor, then its heads)."""
    out: list[Entity] = []
    if platform == "sensor":
        out.append(DoserHeadsSensor(manager, pump))
    for head in sorted(pump.heads):
        out.extend(_head_entities(manager, pump, head, platform))
    return out


@callback
def async_setup_doser_platform(
    hass: HomeAssistant,
    entry: ConfigEntry[Any],
    async_add_entities: AddConfigEntryEntitiesCallback,
    platform: str,
) -> None:
    """Add a platform's doser entities, now and for the pumps (or heads)
    found later."""
    manager: DoserManager = entry.runtime_data.dosers
    added: set[str] = set()

    @callback
    def _add(device_id: str) -> None:
        pump = manager.pumps.get(device_id)
        if pump is None:
            return
        new = [
            entity
            for entity in doser_entities(manager, pump, platform)
            if entity.unique_id not in added
        ]
        added.update(str(entity.unique_id) for entity in new)
        if new:
            async_add_entities(new)

    for device_id in list(manager.pumps):
        _add(device_id)
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_DOSER_ADDED, _add))
