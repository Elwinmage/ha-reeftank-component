"""Chihiros dosing pumps driven by reeftank: map, regulation, maintenance.

The chihiros integration is not loaded: its pump is a device and entity
registry entries with states, as it leaves them. The services reeftank calls
on its entities (number.set_value, button.press) are recorded.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any, cast

import pytest
from conftest import sample_document, state_of
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.reeftank.advice import DOSE_ADVISORS
from custom_components.reeftank.const import DOMAIN
from custom_components.reeftank.doser import chihiros, schedule
from custom_components.reeftank.doser.chihiros import ChihirosPump
from custom_components.reeftank.doser.maintenance import TASKS, days_left
from custom_components.reeftank.doser.regulation import (
    HeadSettings,
    HeadState,
    flag_suspects,
)
from custom_components.reeftank.doser.schedule import scaled_slots

ADDRESS = "AA:BB:CC:DD:EE:01"

DAY_OPTIONS = ["everyday", "weekdays", "weekend", "monday", "monday_wednesday"]

# (platform, unique id suffix, translation key, state[, attributes]) of a head
HEAD: list[tuple[Any, ...]] = [
    ("button", "dose", "pump_dose", "unknown"),
    ("number", "dose_volume", "pump_dose_volume", "1.0"),
    ("switch", "schedule", "pump_schedule", "on"),
    ("button", "schedule_save", "pump_schedule_save", "unknown"),
    ("select", "schedule_type", "pump_schedule_type", "single"),
    (
        "select",
        "schedule_days",
        "pump_schedule_days",
        "everyday",
        {"options": DAY_OPTIONS},
    ),
    ("number", "daily_dose", "pump_daily_dose", "10.0"),
    ("time", "dose_time", "pump_dose_time", "09:30:00"),
    ("number", "hourly_minute", "pump_hourly_minute", "15"),
    ("number", "timer_1_ml", "pump_timer_volume", "3.0"),
    ("number", "timer_2_ml", "pump_timer_volume", "1.0"),
    ("time", "timer_1_time", "pump_timer_time", "08:00:00"),
    ("time", "timer_2_time", "pump_timer_time", "20:00:00"),
    ("time", "window_1_start", "pump_window_start", "08:00:00"),
    ("time", "window_1_end", "pump_window_end", "20:00:00"),
    ("number", "window_1_count", "pump_window_count", "4"),
    ("time", "window_2_start", "pump_window_start", "21:00:00"),
    ("time", "window_2_end", "pump_window_end", "22:00:00"),
    ("number", "window_2_count", "pump_window_count", "0"),
    ("sensor", "dose_use_in_day_ul", "pump_dosed_today", "4.0"),
    ("sensor", "dosed_today", "pump_ha_doses_today", "0"),
    ("sensor", "last_calibration", "pump_last_calibration", "unknown"),
    ("number", "container_size", "pump_container_size", "500"),
    ("text", "liquid", "pump_liquid", "KH Plus"),
]


class PumpCalls:
    """The services called on the pump's entities (its integration is not
    loaded: they are recorded, not run)."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict[str, Any]]] = []

    def of(self, domain: str, service: str) -> list[dict[str, Any]]:
        return [data for d, s, data in self.calls if (d, s) == (domain, service)]


@pytest.fixture
def pump_calls(hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch) -> PumpCalls:
    recorder = PumpCalls()

    async def record(
        hass: HomeAssistant, domain: str, service: str, data: dict[str, Any]
    ) -> None:
        recorder.calls.append((domain, service, dict(data)))

    monkeypatch.setattr(chihiros, "_async_call", record)
    return recorder


# The entities TheMicDiet's 2.0.0 removed: its schedule editor
V1_EDITOR = (
    "schedule_save",
    "schedule_type",
    "schedule_days",
    "daily_dose",
    "dose_time",
    "hourly_minute",
    "timer_",
    "window_",
)
HEAD_V2 = [entity for entity in HEAD if not entity[1].startswith(V1_EDITOR)]


def make_pump(
    hass: HomeAssistant,
    heads: int = 2,
    address: str = ADDRESS,
    head_entities: list[tuple[Any, ...]] = HEAD,
) -> dict[str, Any]:
    """A Chihiros pump as its integration registers it (``HEAD_V2``: 2.0.0)."""
    entry = MockConfigEntry(domain="chihiros", title="Dosing Pump", unique_id=address)
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        connections={(dr.CONNECTION_BLUETOOTH, address)},
        manufacturer="Chihiros",
        model="Dosing Pump",
        name="DYDOSE4",
    )
    ent_reg = er.async_get(hass)
    ids: dict[int, dict[str, str]] = {}
    tag = address[-2:].lower()  # "p01_...": the entities of a pump
    for head in range(1, heads + 1):
        for platform, suffix, key, state, *attributes in head_entities:
            entity = ent_reg.async_get_or_create(
                platform,
                "chihiros",
                f"{address}_dosing_pump_{head}_{suffix}",
                device_id=device.id,
                config_entry=cast(Any, entry),
                translation_key=key,
                suggested_object_id=f"p{tag}_{head}_{suffix}",
            )
            hass.states.async_set(entity.entity_id, state, *attributes)
            ids.setdefault(head, {})[suffix] = entity.entity_id
    calibrate = ent_reg.async_get_or_create(
        "button",
        "chihiros",
        f"{address}_dosing_pump_calibrate",
        device_id=device.id,
        config_entry=cast(Any, entry),
        translation_key="calibrate_pump",
        suggested_object_id=f"p{tag}_calibrate",
    )
    return {"device_id": device.id, "ids": ids, "calibrate": calibrate.entity_id}


async def start(
    hass: HomeAssistant, placed: str | None = None, **doc: Any
) -> MockConfigEntry:
    """Reeftank set up with the sample aquarium (the pump placed on it)."""
    assert await async_setup_component(hass, "http", {})
    entry = MockConfigEntry(domain=DOMAIN, title="ReefTank", data={})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    document = {**sample_document(), "id": "a1b2", "water_volume_l": 400, **doc}
    if placed:
        document["views"]["front"]["elements"].append(
            {"id": "e9", "kind": "device", "device_id": placed, "pos": [0.5, 0.5]}
        )
    await entry.runtime_data.async_save(document)
    await hass.async_block_till_done()
    return entry


def reeftank_entity(
    hass: HomeAssistant, device_id: str, head: int | None, key: str
) -> str:
    where = "" if head is None else f"_{head}"
    entity_id = er.async_get(hass).async_get_entity_id(
        _platform(key), DOMAIN, f"doser_{device_id}{where}_{key}"
    )
    assert entity_id is not None, key
    return entity_id


def entry_profile(hass: HomeAssistant, pump: dict[str, Any]) -> str:
    return chihiros.find_pumps(hass)[pump["device_id"]].profile.name


def _platform(key: str) -> str:
    if key.endswith("_notify"):
        return "switch"
    if key.endswith("_last_reset"):
        return "date"
    if "_interval_" in key or key in (
        "regulation_target",
        "regulation_potency",
        "regulation_tolerance",
        "regulation_tank_volume",
        "regulation_max_change",
        "regulation_correction_days",
        "regulation_measurement",
        "regulation_reagent",
        "regulation_reagent_left",
    ):
        return "number"
    if key in (
        "regulation_mode",
        "regulation_parameter",
        "regulation_test_kit",
        "doser_supplement",
    ):
        return "select"
    if key in (
        "regulation_record",
        "regulation_apply",
        "regulation_dismiss",
    ) or key.startswith("maint_"):
        return "button"
    return "sensor"


async def call(
    hass: HomeAssistant, domain: str, service: str, entity_id: str, **data: Any
) -> None:
    await hass.services.async_call(
        domain, service, {"entity_id": entity_id, **data}, blocking=True
    )
    await hass.async_block_till_done()


async def water_test(hass: HomeAssistant, parameter: str, value: float) -> None:
    await hass.services.async_call(
        DOMAIN,
        "water_test",
        {"aquarium": "a1b2", "parameter": parameter, "value": value},
        blocking=True,
    )
    await hass.async_block_till_done()


async def assisted(
    hass: HomeAssistant, device_id: str, head: int = 1, potency: float = 1.0
) -> None:
    await call(
        hass,
        "number",
        "set_value",
        reeftank_entity(hass, device_id, head, "regulation_potency"),
        value=potency,
    )
    await call(
        hass,
        "select",
        "select_option",
        reeftank_entity(hass, device_id, head, "regulation_mode"),
        option="assisted",
    )


# =============================================================================
# The map
# =============================================================================


async def test_map_of_the_pump(hass: HomeAssistant) -> None:
    pump = make_pump(hass)
    await start(hass)
    state = state_of(
        hass, reeftank_entity(hass, pump["device_id"], None, "doser_heads")
    )
    assert state.state == "2"
    heads = state.attributes["heads"]
    assert heads["1"]["pump_dose"] == pump["ids"][1]["dose"]
    assert heads["2"]["pump_timer_volume_2"] == pump["ids"][2]["timer_2_ml"]
    assert heads["1"]["pump_timer_time_1"] == pump["ids"][1]["timer_1_time"]
    assert state.attributes["common"]["calibrate_pump"] == pump["calibrate"]
    assert state.attributes["missing"] == []
    assert state.attributes["aquarium"] == "a1b2"  # the only aquarium
    assert state.attributes["integration"] == "chihiros"
    assert entry_profile(hass, pump) == "themicdiet"
    # On the pump's own device
    entry = er.async_get(hass).async_get(
        reeftank_entity(hass, pump["device_id"], 1, "regulation_mode")
    )
    assert entry is not None and entry.device_id == pump["device_id"]
    status = state_of(
        hass, reeftank_entity(hass, pump["device_id"], 1, "regulation_status")
    )
    assert status.attributes["channel"] == 1
    assert status.state == "off"


async def test_pump_found_later_and_head_added(hass: HomeAssistant) -> None:
    entry = await start(hass)
    assert entry.runtime_data.dosers.pumps == {}
    pump = make_pump(hass, heads=1)
    await hass.async_block_till_done()
    assert reeftank_entity(hass, pump["device_id"], 1, "regulation_mode")
    # The pump gets a second head (its count changed in its integration)
    ent_reg = er.async_get(hass)
    for platform, suffix, key, *_rest in HEAD:
        ent_reg.async_get_or_create(
            platform,
            "chihiros",
            f"{ADDRESS}_dosing_pump_2_{suffix}",
            device_id=pump["device_id"],
            translation_key=key,
        )
    await hass.async_block_till_done()
    assert reeftank_entity(hass, pump["device_id"], 2, "regulation_mode")
    heads = state_of(
        hass, reeftank_entity(hass, pump["device_id"], None, "doser_heads")
    )
    assert heads.state == "2"
    # A rename of an entity remaps; another change does not
    ent_reg.async_update_entity(pump["ids"][1]["dose"], name="Dose now")
    ent_reg.async_update_entity(
        pump["ids"][1]["dose"], new_entity_id="button.renamed_dose"
    )
    await hass.async_block_till_done()
    heads = state_of(
        hass, reeftank_entity(hass, pump["device_id"], None, "doser_heads")
    )
    assert heads.attributes["heads"]["1"]["pump_dose"] == "button.renamed_dose"


async def test_missing_entities_are_reported(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    er.async_get(hass).async_remove(pump["ids"][1]["liquid"])
    er.async_get(hass).async_remove(pump["ids"][1]["timer_1_ml"])
    er.async_get(hass).async_remove(pump["ids"][1]["timer_2_ml"])
    await start(hass)
    heads = state_of(
        hass, reeftank_entity(hass, pump["device_id"], None, "doser_heads")
    )
    assert heads.attributes["missing"] == ["pump_liquid", "pump_timer_volume"]


def test_find_pumps_skips_what_is_not_a_pump(hass: HomeAssistant) -> None:
    ent_reg = er.async_get(hass)
    entry = MockConfigEntry(domain="chihiros")
    entry.add_to_hass(hass)
    lamp = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("chihiros", "lamp")}
    )
    ent_reg.async_get_or_create(
        "light", "chihiros", "lamp_white", device_id=lamp.id, translation_key="white"
    )
    ent_reg.async_get_or_create("light", "chihiros", "nokey", device_id=lamp.id)
    ent_reg.async_get_or_create(
        "light", "chihiros", "nodevice", translation_key="white"
    )
    ent_reg.async_get_or_create(
        "light", "other", "x", device_id=lamp.id, translation_key="pump_dose"
    )
    assert chihiros.find_pumps(hass) == {}
    ent_reg.async_get_or_create(
        "button",
        "chihiros",
        "x_dosing_pump_1_dose",
        device_id=lamp.id,
        translation_key="pump_dose",
    )
    assert set(chihiros.find_pumps(hass)) == {lamp.id}


def test_head_keys_and_slots() -> None:
    taken: dict[str, str] = {"pump_dose": "x"}
    assert (
        chihiros._head_key("pump_window_start", "window_2_start", {})
        == "pump_window_start_2"
    )
    assert chihiros._head_key("pump_dose", "dose", taken) == "pump_dose_dose"
    pump = ChihirosPump(
        "d",
        "n",
        "m",
        heads={1: {"pump_timer_volume_10": "b", "pump_timer_volume_2": "a"}},
    )
    assert pump.slots(1, "pump_timer_volume") == ["a", "b"]
    assert pump.entity(3, "pump_dose") is None


def test_scaled_slots() -> None:
    assert scaled_slots([3.0, 1.0], 6.0) == [4.5, 1.5]
    assert scaled_slots([1.0, 1.0, 1.0], 1.0) == [0.4, 0.3, 0.3]
    assert scaled_slots([2.0, 0.0], 0.0) == [0.0, 0.0]
    with pytest.raises(ValueError):
        scaled_slots([0.0], 2.0)


async def test_reading_the_pump(hass: HomeAssistant) -> None:
    pump_ids = make_pump(hass, heads=1)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    ids = pump_ids["ids"][1]
    assert schedule.current_dose(hass, pump, 1) == 10.0
    hass.states.async_set(ids["schedule_type"], "timer")
    assert schedule.current_dose(hass, pump, 1) == 4.0
    hass.states.async_set(ids["schedule"], "off")
    assert schedule.current_dose(hass, pump, 1) == 0.0
    assert chihiros.dosed_today(hass, pump, 1) == 4.0
    hass.states.async_set(ids["dose_use_in_day_ul"], "nan")
    assert chihiros.dosed_today(hass, pump, 1) is None
    assert chihiros.read_number(hass, None) is None
    assert chihiros.read_number(hass, "sensor.none") is None
    assert chihiros.liquid(hass, pump, 1) == "KH Plus"
    hass.states.async_set(ids["liquid"], "")
    assert chihiros.liquid(hass, pump, 1) is None
    empty = ChihirosPump("d", "n", "m")
    assert schedule.read(hass, empty, 1)["type"] is None
    assert schedule.running(hass, empty, 1) is False


async def test_apply_dose_on_the_pump(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    pump_ids = make_pump(hass, heads=1)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    ids = pump_ids["ids"][1]
    await schedule.async_apply_dose(hass, pump, 1, 12.5)
    assert {"entity_id": ids["daily_dose"], "value": 12.5} in pump_calls.of(
        "number", "set_value"
    )
    assert [c["entity_id"] for c in pump_calls.of("button", "press")] == [
        ids["schedule_save"]
    ]
    # Timer: the slots rescaled
    pump_calls.calls.clear()
    hass.states.async_set(ids["schedule_type"], "timer")
    await schedule.async_apply_dose(hass, pump, 1, 8.0)
    volumes = {c["entity_id"]: c["value"] for c in pump_calls.of("number", "set_value")}
    assert volumes == {ids["timer_1_ml"]: 6.0, ids["timer_2_ml"]: 2.0}
    # No program
    hass.states.async_set(ids["schedule_type"], "unknown")
    with pytest.raises(ValueError, match="no program"):
        await schedule.async_apply_dose(hass, pump, 1, 8.0)


# =============================================================================
# Regulation
# =============================================================================


async def test_assisted_dosing_end_to_end(
    hass: HomeAssistant, pump_calls: PumpCalls, freezer: FrozenDateTimeFactory
) -> None:
    pump = make_pump(hass)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    status = reeftank_entity(hass, device_id, 1, "regulation_status")
    proposed = reeftank_entity(hass, device_id, 1, "regulation_proposed_dose")

    await call(
        hass,
        "select",
        "select_option",
        reeftank_entity(hass, device_id, 1, "regulation_mode"),
        option="assisted",
    )
    assert state_of(hass, status).state == "not_configured"
    assert state_of(hass, status).attributes["missing"] == ["potency"]
    await assisted(hass, device_id, potency=1.0)
    assert state_of(hass, status).state == "waiting_data"

    # 4 dKH per 100 L... a low KH: a higher dose is proposed
    await water_test(hass, "kh", 7.0)
    assert state_of(hass, status).state == "proposal"
    dose = float(state_of(hass, proposed).state)
    assert dose > 10.0
    assert state_of(hass, proposed).attributes["current_dose"] == 10.0
    last = state_of(
        hass, reeftank_entity(hass, device_id, 1, "regulation_last_measurement")
    )
    assert float(last.state) == 7.0
    assert last.attributes["aquarium"] == "a1b2"
    assert last.attributes["reef_parameter"] == "kh"
    assert last.attributes["measurements"][-1]["value"] == 7.0

    await call(
        hass, "button", "press", reeftank_entity(hass, device_id, 1, "regulation_apply")
    )
    assert pump_calls.of("number", "set_value")[-1] == {
        "entity_id": pump["ids"][1]["daily_dose"],
        "value": dose,
    }
    assert (
        pump_calls.of("button", "press")[-1]["entity_id"]
        == pump["ids"][1]["schedule_save"]
    )
    # Applied: nothing more until a new test
    assert state_of(hass, status).state == "in_range"
    assert state_of(hass, proposed).state == "unknown"
    hass.states.async_set(pump["ids"][1]["daily_dose"], str(dose))
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    entry.runtime_data.dosers.regulator.async_tests_changed("a1b2")
    assert state_of(hass, status).state == "in_range"

    # A new test two days later: a new proposal, dismissed
    freezer.tick(timedelta(days=2))
    await water_test(hass, "kh", 7.6)
    assert state_of(hass, status).state in ("proposal", "dose_confirmed")
    await call(
        hass,
        "button",
        "press",
        reeftank_entity(hass, device_id, 1, "regulation_dismiss"),
    )
    history = state_of(
        hass, reeftank_entity(hass, device_id, 1, "regulation_last_measurement")
    )
    actions = [change["action"] for change in history.attributes["dose_changes"]]
    assert actions[0] == "applied" and actions[-1] == "dismissed"
    # Nothing pending: apply and dismiss do nothing
    await call(
        hass, "button", "press", reeftank_entity(hass, device_id, 1, "regulation_apply")
    )
    await call(
        hass,
        "button",
        "press",
        reeftank_entity(hass, device_id, 1, "regulation_dismiss"),
    )

    # Another aquarium's tests do not concern the pump
    entry.runtime_data.dosers.regulator.async_tests_changed("other")
    # A head out of assisted mode is not looked at
    await call(
        hass,
        "select",
        "select_option",
        reeftank_entity(hass, device_id, 1, "regulation_mode"),
        option="off",
    )
    assert state_of(hass, status).state == "off"
    await water_test(hass, "kh", 7.2)


async def test_confirmed_dose_and_record_button(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    await assisted(hass, device_id)
    # Typed in, then recorded from the head (in the aquarium's history)
    await call(
        hass,
        "number",
        "set_value",
        reeftank_entity(hass, device_id, 1, "regulation_measurement"),
        value=8.1,
    )
    await call(
        hass,
        "button",
        "press",
        reeftank_entity(hass, device_id, 1, "regulation_record"),
    )
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert entry.runtime_data.monitoring.last_test("a1b2", "kh")[1] == 8.1
    status = reeftank_entity(hass, device_id, 1, "regulation_status")
    # In tolerance of the target, no consumption known: the dose holds
    assert state_of(hass, status).state == "dose_confirmed"
    await call(
        hass, "button", "press", reeftank_entity(hass, device_id, 1, "regulation_apply")
    )
    assert pump_calls.of("button", "press") == []  # nothing sent: confirmed
    history = state_of(
        hass, reeftank_entity(hass, device_id, 1, "regulation_last_measurement")
    )
    assert history.attributes["dose_changes"][-1]["action"] == "confirmed"


async def test_test_kit_and_reagent(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    kit = reeftank_entity(hass, device_id, 1, "regulation_test_kit")
    reagent = reeftank_entity(hass, device_id, 1, "regulation_reagent")
    options = state_of(hass, kit).attributes["options"]
    assert options[0] == "manual" and len(options) > 1
    assert state_of(hass, reagent).state == "unavailable"
    await call(hass, "select", "select_option", kit, option=options[1])
    attributes = state_of(hass, kit).attributes
    assert attributes["test_id"] and attributes["amount_max"] > 0
    reagent_state = state_of(hass, reagent)
    assert reagent_state.attributes["unit_of_measurement"] in ("mL", "drops")
    amount = attributes["amount_min"]
    await call(hass, "number", "set_value", reagent, value=amount)
    await call(
        hass,
        "button",
        "press",
        reeftank_entity(hass, device_id, 1, "regulation_record"),
    )
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert entry.runtime_data.monitoring.last_test("a1b2", "kh") is not None
    # What is left in the 1 mL syringe gives the reagent used
    left = reeftank_entity(hass, device_id, 1, "regulation_reagent_left")
    await call(hass, "number", "set_value", left, value=0.35)
    assert state_of(hass, left).state == "0.35"
    assert state_of(hass, reagent).state == "0.65"
    # A setting out of bounds is refused
    with pytest.raises(HomeAssistantError):
        await call(hass, "number", "set_value", reagent, value=99.9)
    # Back to typed in: the label of the current test is kept as an option
    await call(hass, "select", "select_option", kit, option="manual")
    assert state_of(hass, kit).state == "manual"


async def test_parameter_change_and_units(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    parameter = reeftank_entity(hass, device_id, 1, "regulation_parameter")
    target = reeftank_entity(hass, device_id, 1, "regulation_target")
    assert "salinity" not in state_of(hass, parameter).attributes["options"]
    await call(hass, "select", "select_option", parameter, option="i")
    # Iodine: the regulation counts ppm, reeftank ppb
    assert state_of(hass, target).attributes["unit_of_measurement"] == "ppm"
    await water_test(hass, "i", 60)
    last = state_of(
        hass, reeftank_entity(hass, device_id, 1, "regulation_last_measurement")
    )
    assert float(last.state) == 60.0
    assert last.attributes["unit_of_measurement"] == "ppb"
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    regulator = entry.runtime_data.dosers.regulator
    assert regulator.measured_value(device_id, 1)[0] == pytest.approx(0.06)
    potency = state_of(hass, reeftank_entity(hass, device_id, 1, "regulation_potency"))
    assert potency.attributes["step"] == 0.001
    with pytest.raises(HomeAssistantError):
        await call(hass, "select", "select_option", parameter, option="salinity")


async def test_tank_volume(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    volume = reeftank_entity(hass, device_id, 1, "regulation_tank_volume")
    used = reeftank_entity(hass, device_id, 1, "regulation_tank_volume_used")
    assert state_of(hass, volume).attributes["volume_source"] == "reeftank"
    assert float(state_of(hass, used).state) == 400.0
    await call(hass, "number", "set_value", volume, value=250)
    assert state_of(hass, used).attributes["source"] == "user"
    assert float(state_of(hass, used).state) == 250.0


async def test_no_aquarium(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    entry = await start(hass)
    # A second aquarium, the pump placed on neither
    await entry.runtime_data.async_save(
        {**sample_document(), "id": "c3d4", "name": "Nano"}
    )
    await hass.async_block_till_done()
    await assisted(hass, device_id)
    status = state_of(hass, reeftank_entity(hass, device_id, 1, "regulation_status"))
    assert status.attributes["missing"] == ["aquarium", "tank_volume"]
    with pytest.raises(HomeAssistantError, match="not placed"):
        await call(
            hass,
            "button",
            "press",
            reeftank_entity(hass, device_id, 1, "regulation_record"),
        )
    assert entry.runtime_data.dosers.regulator.series(device_id, 1) == []


async def test_suspect_result_and_confirmation() -> None:
    start_at = dt_util.utcnow()

    def dosed(a: Any, b: Any) -> float:
        return 0.0

    tests = [
        (start_at + timedelta(days=d), v)
        for d, v in ((0, 8.0), (2, 7.8), (4, 7.6), (6, 9.5))
    ]
    series = flag_suspects(tests, "kh", dosed, 0.01, 0.1)
    assert [m.suspect for m in series] == [False, False, False, True]
    # A second test close to the jump confirms it
    tests.append((start_at + timedelta(days=6, hours=2), 9.45))
    series = flag_suspects(tests, "kh", dosed, 0.01, 0.1)
    assert [m.suspect for m in series] == [False, False, False, False, False]
    # Without a known effect, nothing is suspect
    assert not any(m.suspect for m in flag_suspects(tests, "kh", dosed, None, 0.1))


async def test_retest_status(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    await assisted(hass, device_id, potency=0.01)
    hass.states.async_set(pump["ids"][1]["dose_use_in_day_ul"], "0")
    for value in (8.0, 7.9, 7.8):
        await water_test(hass, "kh", value)
        freezer.tick(timedelta(days=2))
    await water_test(hass, "kh", 10.5)
    status = state_of(hass, reeftank_entity(hass, device_id, 1, "regulation_status"))
    assert status.state == "retest_suggested"


def test_settings_from_and_to_the_store() -> None:
    settings = HeadSettings.from_dict(
        {
            "mode": "assisted",
            "parameter": "ca",
            "target": "oops",
            "unknown": 1,
            "last_tests": {"kh": "redsea_kh"},
        }
    )
    assert settings.mode == "assisted" and settings.parameter == "ca"
    assert settings.last_tests == {"kh": "red-sea-foundation-pro-kh"}
    with pytest.raises(ValueError):
        settings.set("mode", "auto")
    with pytest.raises(ValueError):
        settings.set("nope", 1)
    with pytest.raises(ValueError):
        settings.set("target", "x")
    with pytest.raises(ValueError):
        settings.set("target", float("nan"))
    with pytest.raises(ValueError):
        settings.set("last_tests", [])
    with pytest.raises(ValueError):
        settings.set("last_tests", {"kh": 1})
    with pytest.raises(ValueError):
        settings.set("test_kit", "red-sea-foundation-pro-kh")  # a KH test on calcium
    # Back to KH: the test last chosen for it comes back
    settings.set("parameter", "kh")
    assert settings.test_kit == "red-sea-foundation-pro-kh"
    settings.set("last_tests", {"ca": "gone"})
    settings.set("parameter", "ca")
    assert settings.test_kit == "manual"
    assert settings.kit_measurement() is None
    state = HeadState.from_dict(
        {
            "daily": {"2026-01-01": 2, "bad": "x"},
            "history": [{"a": 1}, 3],
            "handled_test": 5,
        }
    )
    assert state.daily == {"2026-01-01": 2.0} and state.handled_test == 5.0
    assert HeadState.from_dict(state.as_dict()).as_dict() == state.as_dict()


async def test_advice_through_reeftank(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    pump = make_pump(hass, heads=2)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    await assisted(hass, device_id, head=1)
    # Head 2 regulates calcium: not asked about KH
    await call(
        hass,
        "select",
        "select_option",
        reeftank_entity(hass, device_id, 2, "regulation_parameter"),
        option="ca",
    )
    await assisted(hass, device_id, head=2)
    report = await hass.services.async_call(
        DOMAIN,
        "water_test",
        {"aquarium": "a1b2", "parameter": "kh", "value": 7.0},
        blocking=True,
        return_response=True,
    )
    await hass.async_block_till_done()
    advice = cast(list[dict[str, Any]], cast(dict[str, Any], report)["advice"])
    assert len(advice) == 1
    assert advice[0]["source"] == "reeftank" and advice[0]["head"] == 1
    assert advice[0]["name"] == "KH Plus" and advice[0]["status"] == "proposal"
    result = await hass.services.async_call(
        DOMAIN,
        "dose_apply",
        {"advice": advice[0]["id"]},
        blocking=True,
        return_response=True,
    )
    assert cast(dict[str, Any], result)["status"] == "applied"
    assert pump_calls.of("number", "set_value")[-1]["value"] == advice[0]["proposed"]
    # Applied once: the same advice again is stale
    result = await hass.services.async_call(
        DOMAIN,
        "dose_apply",
        {"advice": advice[0]["id"]},
        blocking=True,
        return_response=True,
    )
    assert cast(dict[str, Any], result)["status"] == "stale"
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    regulator = entry.runtime_data.dosers.regulator
    assert await regulator.async_apply_advice("nope:1:x") == {
        "applied": False,
        "status": "unknown",
    }


async def test_advice_after_a_dose_changed_on_the_pump(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    await assisted(hass, device_id)
    await water_test(hass, "kh", 7.0)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    regulator = entry.runtime_data.dosers.regulator
    advice = await regulator.async_advise("a1b2", "kh")
    # The dose was changed on the pump meanwhile: worked out again, stale
    hass.states.async_set(pump["ids"][1]["daily_dose"], "15.0")
    result = await regulator.async_apply_advice(advice[0]["id"])
    assert result == {"applied": False, "status": "stale"}
    advice = await regulator.async_advise("a1b2", "kh")
    assert advice[0]["current"] == 15.0
    hass.states.async_set(pump["ids"][1]["daily_dose"], "12.0")
    assert (await regulator.async_advise("a1b2", "kh"))[0]["current"] == 12.0
    # A confirmed dose: applied without sending anything
    hass.states.async_set(pump["ids"][1]["daily_dose"], str(advice[0]["proposed"]))
    regulator.async_tests_changed("a1b2")
    advice = await regulator.async_advise("a1b2", "kh")
    if advice and advice[0]["status"] == "confirmed":
        result = await regulator.async_apply_advice(advice[0]["id"])
        assert result["status"] == "confirmed"


async def test_dosed_volumes_are_logged(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    entry = await start(hass, placed=device_id)
    regulator = entry.runtime_data.dosers.regulator
    today = dt_util.now().date().isoformat()
    assert regulator.head_state(device_id, 1).daily[today] == 4.0
    hass.states.async_set(pump["ids"][1]["dose_use_in_day_ul"], "6.5")
    hass.states.async_set(pump["ids"][1]["dose_use_in_day_ul"], "unavailable")
    hass.states.async_set(pump["ids"][1]["dose_use_in_day_ul"], "3.0")  # lower: kept
    await hass.async_block_till_done()
    assert regulator.head_state(device_id, 1).daily[today] == 6.5
    regulator.log_dosed(device_id, 1, dt_util.now(), -1)
    # Another entity, removed entities: ignored
    hass.states.async_set("sensor.other", "1")
    hass.states.async_remove(pump["ids"][1]["dose_use_in_day_ul"])
    await hass.async_block_till_done()
    assert regulator.current_dose("unknown", 1) == 0.0


# =============================================================================
# Maintenance
# =============================================================================


async def test_maintenance_tasks(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    pump = make_pump(hass, heads=2)
    device_id = pump["device_id"]
    await start(hass, placed=device_id)
    button = reeftank_entity(hass, device_id, 2, "maint_doser_calibration")
    state = state_of(hass, button)
    assert state.attributes["reef_role"] == "maint_doser_head_2_calibration"
    assert state.attributes["task_key"] == "doser_head_2_calibration"
    assert (
        state.attributes["days_left"] is None
        and state.attributes["interval_days"] == 28
    )
    await call(hass, "button", "press", button)
    assert state_of(hass, button).attributes["days_left"] == 28

    interval = reeftank_entity(
        hass, device_id, 2, "maint_doser_calibration_interval_weeks"
    )
    assert (
        state_of(hass, interval).attributes["reef_role"]
        == "maint_doser_head_2_calibration_interval_weeks"
    )
    await call(hass, "number", "set_value", interval, value=2)
    assert state_of(hass, button).attributes["interval_days"] == 14
    assert float(state_of(hass, interval).state) == 2.0

    notify = reeftank_entity(hass, device_id, 2, "maint_doser_calibration_notify")
    await call(hass, "switch", "turn_off", notify)
    assert state_of(hass, notify).state == "off"
    assert state_of(hass, notify).attributes["icon"] == "mdi:bell-off"
    assert state_of(hass, button).attributes["notify"] is False
    await call(hass, "switch", "turn_on", notify)
    assert state_of(hass, notify).attributes["icon"] == "mdi:bell-ring"

    last = reeftank_entity(hass, device_id, 2, "maint_doser_tube_last_reset")
    assert state_of(hass, last).state == "unknown"
    day = (dt_util.now() - timedelta(days=200)).date()
    await call(hass, "date", "set_value", last, date=day.isoformat())
    assert state_of(hass, last).state == day.isoformat()
    tube = state_of(hass, reeftank_entity(hass, device_id, 2, "maint_doser_tube"))
    assert tube.attributes["overdue"] is True and tube.attributes["days_left"] == -20


async def test_calibration_follows_the_pump(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    calibrated = (dt_util.utcnow() - timedelta(days=3)).replace(microsecond=0)
    hass.states.async_set(pump["ids"][1]["last_calibration"], calibrated.isoformat())
    await start(hass, placed=device_id)
    await hass.async_block_till_done()
    button = reeftank_entity(hass, device_id, 1, "maint_doser_calibration")
    assert state_of(hass, button).attributes["days_left"] == 25
    # An older or same date does not go back; a newer one stamps
    hass.states.async_set(
        pump["ids"][1]["last_calibration"], (calibrated - timedelta(days=9)).isoformat()
    )
    hass.states.async_set(pump["ids"][1]["last_calibration"], "unknown")
    await hass.async_block_till_done()
    assert state_of(hass, button).attributes["days_left"] == 25
    hass.states.async_set(
        pump["ids"][1]["last_calibration"], dt_util.utcnow().isoformat()
    )
    await hass.async_block_till_done()
    assert state_of(hass, button).attributes["days_left"] == 28
    # The tube is not stamped by a calibration
    tube = state_of(hass, reeftank_entity(hass, device_id, 1, "maint_doser_tube"))
    assert tube.attributes["days_left"] is None


def test_days_left() -> None:
    assert days_left(None, 10) is None
    assert days_left(dt_util.now(), 10) == 10
    assert [task.key for task in TASKS] == ["calibration", "tube"]


# =============================================================================
# Lifecycle
# =============================================================================


async def test_state_survives_a_reload_and_unload(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    entry = await start(hass, placed=device_id)
    await assisted(hass, device_id, potency=2.5)
    await call(
        hass, "button", "press", reeftank_entity(hass, device_id, 1, "maint_doser_tube")
    )
    assert DOSE_ADVISORS in hass.data and "reeftank" in hass.data[DOSE_ADVISORS]
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    potency = state_of(hass, reeftank_entity(hass, device_id, 1, "regulation_potency"))
    assert float(potency.state) == 2.5
    tube = state_of(hass, reeftank_entity(hass, device_id, 1, "maint_doser_tube"))
    assert tube.attributes["last_reset"] is not None
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert "reeftank" not in hass.data[DOSE_ADVISORS]


async def test_entities_without_their_pump(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    entry = await start(hass, placed=device_id)
    manager = entry.runtime_data.dosers
    manager.regulator.pumps = {}
    manager.store.notify()
    await hass.async_block_till_done()
    assert (
        state_of(hass, reeftank_entity(hass, device_id, None, "doser_heads")).state
        == "unavailable"
    )
    assert (
        state_of(hass, reeftank_entity(hass, device_id, 1, "regulation_mode")).state
        == "unavailable"
    )


async def test_listeners_can_be_removed(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    entry = await start(hass, placed=pump["device_id"])
    store = entry.runtime_data.dosers.store
    seen: list[int] = []
    remove = store.async_add_listener(lambda: seen.append(1))
    store.notify()
    remove()
    store.notify()
    assert seen == [1]


async def test_doser_platform_ignores_unknown_pumps(hass: HomeAssistant) -> None:
    entry = await start(hass)
    from homeassistant.helpers.dispatcher import async_dispatcher_send

    from custom_components.reeftank.doser import SIGNAL_DOSER_ADDED

    async_dispatcher_send(hass, SIGNAL_DOSER_ADDED, "nope")
    await hass.async_block_till_done()
    assert entry.runtime_data.dosers.pumps == {}


def _entity(hass: HomeAssistant, platform: str, unique_id: str) -> Any:
    return next(
        e
        for e in hass.data["entity_components"][platform].entities
        if e.unique_id == unique_id
    )


async def test_edges_of_the_entities(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    entry = await start(hass, placed=device_id)
    manager = entry.runtime_data.dosers
    heads = _entity(hass, "sensor", f"doser_{device_id}_doser_heads")
    target = _entity(hass, "number", f"doser_{device_id}_1_regulation_target")
    with pytest.raises(HomeAssistantError):
        await target._async_set("target", "not a number")
    from custom_components.reeftank.doser.entities import doser_entities

    assert doser_entities(manager, manager.pumps[device_id], "update") == []
    manager.regulator.pumps = {}
    assert heads._extra_attributes() == {}
    # An aquarium watched once
    manager._watch_aquarium("a1b2")
    manager._watch_aquarium("a1b2")


async def test_review_when_the_aquarium_changes(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    entry = await start(hass, placed=device_id)
    await assisted(hass, device_id)
    used = reeftank_entity(hass, device_id, 1, "regulation_tank_volume_used")
    doc = entry.runtime_data.store.get("a1b2")
    await entry.runtime_data.async_save({**doc, "water_volume_l": 300})
    await hass.async_block_till_done()
    assert float(state_of(hass, used).state) == 300.0


async def test_confirmed_advice(hass: HomeAssistant, pump_calls: PumpCalls) -> None:
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    entry = await start(hass, placed=device_id)
    await assisted(hass, device_id)
    await water_test(hass, "kh", 8.1)
    regulator = entry.runtime_data.dosers.regulator
    advice = await regulator.async_advise("a1b2", "kh")
    assert advice[0]["status"] == "confirmed"
    result = await regulator.async_apply_advice(advice[0]["id"])
    assert result == {"applied": False, "status": "confirmed", "dose": 10.0}
    assert pump_calls.calls == []


async def test_reading_numbers_and_calling_the_pump(hass: HomeAssistant) -> None:
    pump = make_pump(hass, heads=1)
    assert chihiros.read_number(hass, pump["ids"][1]["liquid"]) is None
    seen: list[dict[str, Any]] = []

    async def handler(call: Any) -> None:
        seen.append(dict(call.data))

    hass.services.async_register("test", "set", handler)
    await chihiros._async_call(hass, "test", "set", {"value": 1})
    assert seen == [{"value": 1}]
    with pytest.raises(ValueError, match="unknown parameter"):
        HeadSettings().set("parameter", "salinity")


async def test_supplement_of_a_head(
    hass: HomeAssistant, pump_calls: PumpCalls, monkeypatch: pytest.MonkeyPatch
) -> None:
    from custom_components.reeftank.doser import supplements
    from custom_components.reeftank.doser.supplements import NO_SUPPLEMENT_UID

    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    # A supplement entity of an earlier version (a sensor) goes away
    old = er.async_get(hass).async_get_or_create(
        "sensor", DOMAIN, f"doser_{device_id}_1_doser_supplement"
    )
    await start(hass, placed=device_id)
    assert er.async_get(hass).async_get(old.entity_id) is None
    select = reeftank_entity(hass, device_id, 1, "doser_supplement")
    # No supplement chosen: drawn from the name the integration keeps
    state = state_of(hass, select)
    assert state.state == "none"
    assert state.attributes["supplement"]["uid"] == "chihiros-kh_plus"
    assert state.attributes["channel"] == 1
    catalog = supplements.supplements(hass)
    assert state.attributes["options"][0] == "none"
    assert len(state.attributes["options"]) == len(catalog) + 1
    chosen = next(s for s in catalog if s["sizes"])
    await call(hass, "select", "select_option", select, option=chosen["fullname"])
    state = state_of(hass, select)
    assert state.state == chosen["fullname"]
    assert state.attributes["supplement"]["uid"] == chosen["uid"]
    # The integration gets the bottle and the name
    assert pump_calls.of("number", "set_value") == [
        {"entity_id": pump["ids"][1]["container_size"], "value": max(chosen["sizes"])}
    ]
    assert (
        pump_calls.of("text", "set_value")[0]["entity_id"] == pump["ids"][1]["liquid"]
    )
    entity = _entity(hass, "select", f"doser_{device_id}_1_doser_supplement")
    with pytest.raises(HomeAssistantError, match="Unknown supplement"):
        await entity.async_select_option("Nope")
    # A supplement the catalog dropped stays, shown by its uid
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    store = entry.runtime_data.dosers.store
    await store.async_set_supplement(device_id, 1, "gone")
    await hass.async_block_till_done()
    state = state_of(hass, select)
    assert state.state == "gone" and "gone" in state.attributes["options"]
    # Back to none: an empty head, even while the integration keeps the
    # name of its liquid; the integration is asked to clear it
    pump_calls.calls.clear()
    await call(hass, "select", "select_option", select, option="none")
    state = state_of(hass, select)
    assert state.state == "none" and state.attributes["supplement"]["uid"] == "null"
    assert pump_calls.of("text", "set_value") == [
        {"entity_id": pump["ids"][1]["liquid"], "value": ""}
    ]
    # Never chosen: named after the integration's liquid, else nothing
    await store.async_set_supplement(device_id, 1, None)
    await hass.async_block_till_done()
    assert state_of(hass, select).attributes["supplement"]["uid"] == "chihiros-kh_plus"
    hass.states.async_set(pump["ids"][1]["liquid"], "unknown")
    await hass.async_block_till_done()
    await store.async_set_supplement(device_id, 1, NO_SUPPLEMENT_UID)
    await hass.async_block_till_done()
    state = state_of(hass, select)
    assert state.state == "none" and state.attributes["supplement"]["uid"] == "null"

    # An integration refusing a value leaves its own
    async def refuse(*_args: Any) -> None:
        raise HomeAssistantError("too long")

    monkeypatch.setattr(chihiros, "_async_call", refuse)
    await call(hass, "select", "select_option", select, option=chosen["fullname"])
    assert state_of(hass, select).state == chosen["fullname"]
    await call(hass, "select", "select_option", select, option="none")
    assert state_of(hass, select).state == "none"
    # A supplement without sizes leaves the bottle
    from custom_components.reeftank.doser.entities import (
        async_dress_head,
        async_undress_head,
    )

    calls = PumpCalls()

    async def record(_hass: Any, domain: str, service: str, data: Any) -> None:
        calls.calls.append((domain, service, data))

    monkeypatch.setattr(chihiros, "_async_call", record)
    found = entry.runtime_data.dosers.pumps[device_id]
    await async_dress_head(hass, found, 1, {"name": "X", "sizes": []})
    assert calls.of("number", "set_value") == []
    # A head whose integration keeps no liquid name
    calls.calls.clear()
    monkeypatch.setattr(found, "entity", lambda *_args: None)
    await async_undress_head(hass, found, 1)
    assert calls.calls == []
    # Without its pump
    entry.runtime_data.dosers.regulator.pumps = {}
    await entity.async_select_option("none")
    await store.async_set_supplement(device_id, 1, None)
    assert entity._supplement()["uid"] == "null"
    await store.async_set_supplement(device_id, 1, chosen["uid"])
    await entity.async_select_option(chosen["fullname"])
    assert supplements.supplement_by_uid(hass, None) is None
    assert supplements.supplement_by_uid(None, chosen["uid"]) is not None


def _hidden(hass: HomeAssistant, device_id: str, head: int) -> dict[str, Any]:
    """hidden_by of reeftank's entities of a head, by key."""
    prefix = f"doser_{device_id}_{head}_"
    return {
        entry.unique_id.removeprefix(prefix): entry.hidden_by
        for entry in er.async_get(hass).entities.values()
        if entry.platform == DOMAIN and entry.unique_id.startswith(prefix)
    }


async def test_regulation_entities_hidden_while_off(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    """The assisted dosing entities show on the heads using it only."""
    by_us = er.RegistryEntryHider.INTEGRATION
    by_user = er.RegistryEntryHider.USER
    pump = make_pump(hass, heads=2)
    device_id = pump["device_id"]
    entry = await start(hass, placed=device_id)
    ent_reg = er.async_get(hass)
    for head in (1, 2):
        hidden = _hidden(hass, device_id, head)
        assert {k for k, v in hidden.items() if v} == {
            k for k in hidden if k.startswith("regulation_") and k != "regulation_mode"
        }
        assert set(hidden.values()) == {None, by_us}
    # Hidden, they still have their state (the card uses them)
    target = reeftank_entity(hass, device_id, 1, "regulation_target")
    assert state_of(hass, target).state == "8.0"
    # One the user hides, one the user shows
    consumption = reeftank_entity(hass, device_id, 1, "regulation_consumption")
    ent_reg.async_update_entity(consumption, hidden_by=by_user)
    ent_reg.async_update_entity(target, hidden_by=None)
    mode = reeftank_entity(hass, device_id, 1, "regulation_mode")
    await call(hass, "select", "select_option", mode, option="off")
    assert _hidden(hass, device_id, 1)["regulation_target"] is None
    # Reeftank reloaded: the choices of the user are kept
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert _hidden(hass, device_id, 1)["regulation_target"] is None
    await call(hass, "select", "select_option", mode, option="assisted")
    hidden = _hidden(hass, device_id, 1)
    assert {k for k, v in hidden.items() if v} == {"regulation_consumption"}
    assert _hidden(hass, device_id, 2)["regulation_target"] is by_us
    await call(hass, "select", "select_option", mode, option="off")
    hidden = _hidden(hass, device_id, 1)
    assert hidden["regulation_target"] is by_us
    assert hidden["regulation_consumption"] is by_user


async def test_regulation_entities_of_an_earlier_version(
    hass: HomeAssistant, hass_storage: dict[str, Any], pump_calls: PumpCalls
) -> None:
    """Registered visible before: hidden once, on the heads not using them;
    a head never set up follows the supplement it already has."""
    from custom_components.reeftank.doser import STORAGE_KEY
    from custom_components.reeftank.doser.supplements import supplement_by_fullname

    pump = make_pump(hass, heads=3)
    device_id = pump["device_id"]
    ent_reg = er.async_get(hass)
    for head in (1, 2, 3):
        ent_reg.async_get_or_create(
            "number",
            DOMAIN,
            f"doser_{device_id}_{head}_regulation_target",
            device_id=device_id,
        )
    iodine = supplement_by_fullname(None, "Seachem - Reef Iodine")
    assert iodine is not None
    hass_storage[STORAGE_KEY] = {
        "version": 1,
        "key": STORAGE_KEY,
        "data": {
            "heads": {
                f"{device_id}:1": {"settings": {"mode": "assisted"}},
                f"{device_id}:3": {"settings": {"target": 9.0}},
            },
            "supplements": {f"{device_id}:{h}": iodine["uid"] for h in (1, 2, 3)},
        },
    }
    await start(hass, placed=device_id)
    assert _hidden(hass, device_id, 1)["regulation_target"] is None
    for head in (2, 3):
        assert (
            _hidden(hass, device_id, head)["regulation_target"]
            is er.RegistryEntryHider.INTEGRATION
        )
    parameters = [
        state_of(
            hass, reeftank_entity(hass, device_id, head, "regulation_parameter")
        ).state
        for head in (1, 2, 3)
    ]
    assert parameters == ["kh", "i", "kh"]


async def test_supplement_sets_the_regulation(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    """The parameter and the potency come from the supplement chosen."""
    pump = make_pump(hass, heads=1)
    device_id = pump["device_id"]
    entry = await start(hass, placed=device_id)
    settings = entry.runtime_data.dosers.store.head(device_id, 1).settings
    supplement = reeftank_entity(hass, device_id, 1, "doser_supplement")
    mode = reeftank_entity(hass, device_id, 1, "regulation_mode")
    potency = reeftank_entity(hass, device_id, 1, "regulation_potency")

    async def choose(fullname: str) -> tuple[str, float]:
        await call(hass, "select", "select_option", supplement, option=fullname)
        return settings.parameter, settings.potency

    # Verified label: the potency too
    assert await choose("Red Sea - Potassium (Colors B)") == ("k", 1.75)
    assert settings.target == 400.0
    # No label data: the potency of the bottle before does not stay
    assert await choose("Seachem - Reef Iodine") == ("i", 0.0)
    # Raises nothing regulated: the parameter stays the user's choice
    assert await choose("Brightwell - Koralcolor") == ("i", 0.0)
    # The same one again changes nothing
    settings.potency = 0.7
    assert await choose("Brightwell - Koralcolor") == ("i", 0.7)
    settings.potency = 0.0
    # In use: the settings are the user's, but a potency never set
    await call(hass, "select", "select_option", mode, option="assisted")
    assert await choose("BRS - Liquid alkalinity") == ("i", 0.0)
    assert await choose("Red Sea - Potassium (Colors B)") == ("i", 0.0)
    settings.set("parameter", "k")
    assert await choose("Seachem - Reef Iodine") == ("k", 0.0)
    assert await choose("Red Sea - Potassium (Colors B)") == ("k", 1.75)
    assert state_of(hass, potency).state == "1.75"
    await choose("Seachem - Reef Iodine")
    assert settings.potency == 1.75


def test_supplement_targets(monkeypatch: pytest.MonkeyPatch) -> None:
    from custom_components.reeftank.doser import supplements

    found = {
        s["fullname"]: supplements.supplement_target(None, s["uid"])
        for s in supplements.supplements(None)
    }
    assert found["BRS - Liquid alkalinity"] == ("kh", None)
    assert found["Seachem - Reef Iodine"] == ("i", None)
    assert found["Tropic Marin - Plus-NP"] is None
    assert found["Red Sea - KH/Alkalinity (Foundation B)"] == ("kh", 0.1)
    assert supplements.supplement_target(None, None) is None
    assert supplements.supplement_target(None, "gone") is None
    # An effect on what is not regulated says nothing
    monkeypatch.setattr(
        supplements,
        "_catalog_items",
        lambda _hass: {
            "n": {"kind": "nutrient", "short_name": "N"},
            "p": {"kind": "nutrient", "short_name": "P"},
            "npk": {"kind": "nutrient", "short_name": "NPK"},
            "x": {
                "verified": True,
                "effects": [{"parameter": "sr", "per_ml_per_100l": 1}],
            },
        },
    )
    assert supplements.supplement_target(None, "x") is None
    # Nutrients: nitrogen is tested as nitrate, phosphorus as phosphate; a
    # mix is left to the user
    assert supplements.supplement_target(None, "n") == ("no3", None)
    assert supplements.supplement_target(None, "p") == ("po4", None)
    assert supplements.supplement_target(None, "npk") is None


async def test_dosing_catalogs(hass: HomeAssistant, hass_ws_client: Any) -> None:
    """With a doser: the water tests and parameters of the ReefTech catalog,
    their own device and commands; the species catalog keeps its own."""
    from custom_components.reeftank import catalog_tables, dosing_catalog

    make_pump(hass, heads=1)
    entry = await start(hass)
    assert dosing_catalog.is_set_up(hass)
    ent_reg = er.async_get(hass)
    updates = [
        e.entity_id
        for e in ent_reg.entities.values()
        if e.platform == DOMAIN and e.domain == "update"
    ]
    assert len(updates) == 4  # species, water tests, parameters, supplements
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "reeftank/dosing/catalog", "section": "parameters"}
    )
    answer = await client.receive_json()
    assert answer["result"]["section"] == "parameters"
    assert "kh" in answer["result"]["data"]["items"]
    await client.send_json_auto_id(
        {"type": "reeftank/dosing/catalog", "section": "supplements"}
    )
    answer = await client.receive_json()
    assert answer["result"]["data"]["items"]
    # The regulation reads what the updater loaded
    assert "kh" in catalog_tables.PARAMETERS
    # The catalog devices cannot be removed like an aquarium's
    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, "catalog_water_tests"), entry.entry_id
    )
    assert device is not None
    from custom_components.reeftank import async_remove_config_entry_device

    assert (
        await async_remove_config_entry_device(hass, cast(Any, entry), device) is False
    )
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert not dosing_catalog.is_set_up(hass)


async def test_no_dosing_catalogs_without_doser(hass: HomeAssistant) -> None:
    from custom_components.reeftank import dosing_catalog

    entry = await start(hass)
    assert not dosing_catalog.is_set_up(hass)
    assert (
        dr.async_get(hass).async_get_device_by_identifier(
            (DOMAIN, "catalog_water_tests"), entry.entry_id
        )
        is None
    )
