"""The program of the Chihiros heads, read and written for both integrations.

Neither chihiros integration is loaded: their pumps are registry entries and
states, and the services reeftank calls on them are recorded (``pump_calls``).
"""

from __future__ import annotations

from typing import Any, cast

import pytest
from conftest import state_of
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry
from test_doser import HEAD_V2, PumpCalls, make_pump, reeftank_entity, start

from custom_components.reeftank.const import DOMAIN
from custom_components.reeftank.doser import chihiros, schedule
from custom_components.reeftank.doser.chihiros import SH1FTW, THEMICDIET

SH1FTW_ADDRESS = "AA:BB:CC:DD:EE:02"


@pytest.fixture
def pump_calls(monkeypatch: pytest.MonkeyPatch) -> PumpCalls:
    """The services reeftank calls on the pumps, recorded."""
    recorder = PumpCalls()

    async def record(
        _hass: HomeAssistant, domain: str, service: str, data: dict[str, Any]
    ) -> None:
        recorder.calls.append((domain, service, dict(data)))

    monkeypatch.setattr(chihiros, "_async_call", record)
    return recorder


# (platform, unique id suffix, translation key, state) of a SH1FT-W head
SH1FTW_HEAD = [
    ("button", "dose", "dose", "unknown"),
    ("button", "refill", "refill", "unknown"),
    ("number", "dose_volume", "dose_volume", "1.0"),
    ("number", "capacity", "capacity", "500"),
    ("switch", "active", "pump_active", "on"),
    ("switch", "compensate", "pump_compensate", "off"),
    ("sensor", "dosing_daily_ul", "device_today", "3.5"),
    ("sensor", "dosing_lifetime_ul", "device_total", "120"),
    ("sensor", "dosed_today", "ha_today", "0"),
    ("sensor", "remaining", "remaining", "420"),
    ("sensor", "days_left", "days_left", "40"),
    ("sensor", "plan", "plan", "none"),
    ("sensor", "last_calibration", "last_calibration", "unknown"),
]


def make_sh1ftw_pump(hass: HomeAssistant, heads: int = 2) -> dict[str, Any]:
    """A Chihiros pump as SH1FT-W's integration registers it."""
    entry = MockConfigEntry(domain="chihiros", title="DYDOSE", unique_id=SH1FTW_ADDRESS)
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        connections={(dr.CONNECTION_BLUETOOTH, SH1FTW_ADDRESS)},
        manufacturer="Chihiros",
        model="Dosing Pump",
        name="DYDOSE SH",
    )
    ent_reg = er.async_get(hass)
    ids: dict[int, dict[str, str]] = {}
    for head in range(1, heads + 1):
        for platform, suffix, key, state in SH1FTW_HEAD:
            entity = ent_reg.async_get_or_create(
                platform,
                "chihiros",
                f"{SH1FTW_ADDRESS}_dosing_pump_{head}_{suffix}",
                device_id=device.id,
                config_entry=cast(Any, entry),
                translation_key=key,
                suggested_object_id=f"sh_{head}_{suffix}",
            )
            hass.states.async_set(entity.entity_id, state)
            ids.setdefault(head, {})[suffix] = entity.entity_id
    delay = ent_reg.async_get_or_create(
        "switch",
        "chihiros",
        f"{SH1FTW_ADDRESS}_dosing_delay",
        device_id=device.id,
        config_entry=cast(Any, entry),
        translation_key="dosing_delay",
    )
    return {"device_id": device.id, "ids": ids, "delay": delay.entity_id}


def set_plan(hass: HomeAssistant, entity_id: str, plan: dict[str, Any] | None) -> None:
    hass.states.async_set(entity_id, (plan or {}).get("mode", "none"), plan or {})


# =============================================================================
# Days and times
# =============================================================================


def test_days_and_times() -> None:
    assert schedule.days_of_option("everyday") == [1, 2, 3, 4, 5, 6, 7]
    assert schedule.days_of_option("weekend") == [6, 7]
    assert schedule.days_of_option("monday_wednesday") == [1, 3]
    assert schedule.days_of_option("sunday") == [7]
    assert schedule.days_of_option(None) is None
    assert schedule.days_of_option("someday") is None
    assert schedule.days_of_option("") is None
    options = ["everyday", "weekdays", "monday_wednesday"]
    assert schedule.option_of_days([3, 1], options) == "monday_wednesday"
    assert schedule.option_of_days([], options) == "everyday"
    with pytest.raises(ValueError, match="no day option"):
        schedule.option_of_days([2], options)
    assert schedule.minutes("08:30:00") == 510
    assert schedule.minutes("8:05") == 485
    assert schedule.minutes("24:00") is None
    assert schedule.minutes("unknown") is None
    assert schedule.minutes(None) is None
    assert schedule.hhmm(510) == "08:30"
    assert schedule.hhmm(-5) == "00:00"
    assert schedule.hhmm(5000) == "23:59"


# =============================================================================
# SH1FT-W
# =============================================================================


async def test_sh1ftw_pump_is_mapped(hass: HomeAssistant) -> None:
    pump_ids = make_sh1ftw_pump(hass)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    assert pump.profile is SH1FTW
    head = pump.heads[1]
    ids = pump_ids["ids"][1]
    assert head["pump_dose"] == ids["dose"]
    assert head["pump_schedule"] == ids["active"]
    assert head["pump_plan"] == ids["plan"]
    assert head["pump_dosed_today"] == ids["dosing_daily_ul"]
    assert head["pump_container_size"] == ids["capacity"]
    assert head["pump_container_refilled"] == ids["refill"]
    assert head["pump_container_lasts"] == ids["days_left"]
    assert head["pump_ha_doses_today"] == ids["dosed_today"]
    assert pump.common == {"dosing_delay": pump_ids["delay"]}
    assert chihiros.missing_keys(pump) == []
    assert schedule.capabilities(pump, 1)["types"] == ["single", "timer", "custom"]


async def test_sh1ftw_program_is_read(hass: HomeAssistant) -> None:
    pump_ids = make_sh1ftw_pump(hass, heads=1)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    plan = pump_ids["ids"][1]["plan"]
    assert schedule.read(hass, pump, 1)["type"] is None
    set_plan(
        hass,
        plan,
        {
            "mode": "once",
            "weekdays": ["mon", "wed"],
            "doses": [{"time": "08:00", "ml": 5.0}],
        },
    )
    assert schedule.read(hass, pump, 1) == {
        "type": "single",
        "dd": 5.0,
        "days": [1, 3],
        "time": 480,
    }
    set_plan(
        hass,
        plan,
        {
            "mode": "daily",
            "weekdays": [],
            "doses": [
                {"time": "20:00", "ml": 1.5},
                {"time": "08:00", "ml": 1.5},
                {"time": "nope", "ml": 9},
            ],
        },
    )
    read = schedule.read(hass, pump, 1)
    assert read["type"] == "timer" and read["dd"] == 3.0
    assert read["intervals"] == [
        {"st": 480, "volume": 1.5},
        {"st": 1200, "volume": 1.5},
    ]
    assert read["days"] == [1, 2, 3, 4, 5, 6, 7]
    set_plan(
        hass,
        plan,
        {
            "mode": "spread",
            "weekdays": ["sat", "sun"],
            "doses": [],
            "spread": {"start": "10:00", "minutes": 120, "count": 4, "ml_per_day": 8},
        },
    )
    assert schedule.read(hass, pump, 1) == {
        "type": "custom",
        "dd": 8.0,
        "days": [6, 7],
        "intervals": [{"st": 600, "end": 720, "nd": 4}],
    }
    assert schedule.current_dose(hass, pump, 1) == 8.0
    hass.states.async_set(pump_ids["ids"][1]["active"], "off")
    assert schedule.current_dose(hass, pump, 1) == 0.0


async def test_sh1ftw_program_is_written(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    pump_ids = make_sh1ftw_pump(hass, heads=1)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    device_id = pump_ids["device_id"]
    await schedule.async_write(
        hass, pump, 1, {"type": "single", "dd": 6, "time": 540, "days": [1, 2]}
    )
    await schedule.async_write(
        hass,
        pump,
        1,
        {
            "type": "timer",
            "intervals": [{"st": 1200, "volume": 2}, {"st": 480, "volume": 1}],
        },
    )
    await schedule.async_write(
        hass,
        pump,
        1,
        {"type": "custom", "dd": 8, "intervals": [{"st": 600, "end": 720, "nd": 4}]},
    )
    assert pump_calls.of("chihiros", "set_dosing_program") == [
        {
            "device_id": device_id,
            "pump": 1,
            "mode": "once",
            "weekdays": ["mon", "tue"],
            "doses": [{"time": "09:00", "ml": 6.0}],
        },
        {
            "device_id": device_id,
            "pump": 1,
            "mode": "timer",
            "weekdays": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
            "doses": [{"time": "08:00", "ml": 1.0}, {"time": "20:00", "ml": 2.0}],
        },
        {
            "device_id": device_id,
            "pump": 1,
            "mode": "spread",
            "weekdays": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
            "start": "10:00",
            "duration": 120,
            "count": 4,
            "daily_ml": 8.0,
        },
    ]
    with pytest.raises(ValueError, match="takes no hourly"):
        await schedule.async_write(hass, pump, 1, {"type": "hourly", "dd": 24})
    # The assisted dosing rescales a timer
    pump_calls.calls.clear()
    set_plan(
        hass,
        pump_ids["ids"][1]["plan"],
        {
            "mode": "timer",
            "weekdays": ["mon"],
            "doses": [{"time": "08:00", "ml": 3.0}, {"time": "20:00", "ml": 1.0}],
        },
    )
    await schedule.async_apply_dose(hass, pump, 1, 8.0)
    sent = pump_calls.of("chihiros", "set_dosing_program")[0]
    assert sent["doses"] == [{"time": "08:00", "ml": 6.0}, {"time": "20:00", "ml": 2.0}]
    assert sent["weekdays"] == ["mon"]


# =============================================================================
# TheMicDiet
# =============================================================================


async def test_themicdiet_program_is_read(hass: HomeAssistant) -> None:
    pump_ids = make_pump(hass, heads=1)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    ids = pump_ids["ids"][1]
    assert pump.profile is THEMICDIET
    assert schedule.read(hass, pump, 1) == {
        "type": "single",
        "dd": 10.0,
        "days": [1, 2, 3, 4, 5, 6, 7],
        "time": 570,
    }
    hass.states.async_set(ids["schedule_type"], "auto")
    hass.states.async_set(ids["schedule_days"], "monday_wednesday")
    assert schedule.read(hass, pump, 1)["min"] == 15
    assert schedule.read(hass, pump, 1)["days"] == [1, 3]
    hass.states.async_set(ids["schedule_type"], "timer")
    hass.states.async_set(ids["timer_1_time"], "21:00:00")
    read = schedule.read(hass, pump, 1)
    assert read["intervals"] == [
        {"st": 1200, "volume": 1.0},
        {"st": 1260, "volume": 3.0},
    ]
    assert read["dd"] == 4.0
    hass.states.async_set(ids["schedule_type"], "free")
    hass.states.async_set(ids["schedule_days"], "unknown")
    read = schedule.read(hass, pump, 1)
    assert read["intervals"] == [{"st": 480, "end": 1200, "nd": 4}]
    assert read["days"] == [1, 2, 3, 4, 5, 6, 7]
    caps = schedule.capabilities(pump, 1)
    assert caps["types"] == ["single", "hourly", "timer", "custom"]
    assert (caps["timer_max"], caps["custom_max"]) == (2, 2)
    # The time of a single dose unknown
    hass.states.async_set(ids["schedule_type"], "single")
    hass.states.async_set(ids["dose_time"], "unknown")
    assert schedule.read(hass, pump, 1)["time"] == 0


async def test_themicdiet_program_is_written(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    pump_ids = make_pump(hass, heads=1)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    ids = pump_ids["ids"][1]

    def sent() -> dict[str, Any]:
        out: dict[str, Any] = {}
        for _domain, _service, data in pump_calls.calls:
            out[data["entity_id"]] = data.get(
                "option", data.get("value", data.get("time"))
            )
        pump_calls.calls.clear()
        return out

    await schedule.async_write(
        hass, pump, 1, {"type": "single", "dd": 6, "time": 540, "days": [1, 3]}
    )
    assert sent() == {
        ids["schedule_type"]: "single",
        ids["schedule_days"]: "monday_wednesday",
        ids["daily_dose"]: 6.0,
        ids["dose_time"]: "09:00:00",
        ids["schedule_save"]: None,
    }
    await schedule.async_write(hass, pump, 1, {"type": "hourly", "dd": 24, "min": 30})
    assert sent()[ids["hourly_minute"]] == 30
    await schedule.async_write(
        hass, pump, 1, {"type": "timer", "intervals": [{"st": 600, "volume": 2.5}]}
    )
    written = sent()
    assert written[ids["timer_1_time"]] == "10:00:00"
    assert written[ids["timer_1_ml"]] == 2.5
    assert written[ids["timer_2_ml"]] == 0
    assert ids["daily_dose"] not in written
    # A stopped program is started
    hass.states.async_set(ids["schedule"], "off")
    await schedule.async_write(
        hass,
        pump,
        1,
        {"type": "custom", "dd": 12, "intervals": [{"st": 480, "end": 600, "nd": 3}]},
    )
    assert pump_calls.of("switch", "turn_on") == [{"entity_id": ids["schedule"]}]
    written = sent()
    assert written[ids["window_1_start"]] == "08:00:00"
    assert written[ids["window_1_end"]] == "10:00:00"
    assert written[ids["window_1_count"]] == 3
    assert written[ids["window_2_count"]] == 0
    # An editor entity missing
    del pump.heads[1]["pump_dose_time"]
    with pytest.raises(ValueError, match="no time entity"):
        await schedule.async_write(
            hass, pump, 1, {"type": "single", "dd": 6, "time": 0}
        )


async def test_themicdiet_v2_program_is_read(hass: HomeAssistant) -> None:
    pump_ids = make_pump(hass, heads=1, head_entities=HEAD_V2)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    switch = pump_ids["ids"][1]["schedule"]
    assert pump.profile is THEMICDIET
    assert not pump.has_editor(1)
    assert chihiros.missing_keys(pump) == []
    caps = schedule.capabilities(pump, 1)
    assert caps["types"] == ["single", "hourly", "timer", "custom"]
    assert (caps["timer_max"], caps["custom_max"]) == (4, 2)
    assert schedule.read(hass, pump, 1)["type"] is None
    saved: dict[str, Any] = {
        "type": "single",
        "daily_ml": 6.0,
        "points": [{"start_hour": 9, "start_minute": 30, "volume_ml": 6.0}],
    }
    # The days: a mask, Monday first
    for mask, days in (
        (0b1000000, [1]),
        (0b0000001, [7]),
        (0b1010000, [1, 3]),
        (127, [1, 2, 3, 4, 5, 6, 7]),
        (None, [1, 2, 3, 4, 5, 6, 7]),
        (0, [1, 2, 3, 4, 5, 6, 7]),
    ):
        attributes = {"saved_schedule": {**saved, "frequency": mask}}
        hass.states.async_set(switch, "on", attributes)
        assert schedule.read(hass, pump, 1) == {
            "type": "single",
            "dd": 6.0,
            "days": days,
            "time": 570,
        }


async def test_themicdiet_v2_program_is_written(
    hass: HomeAssistant, pump_calls: PumpCalls
) -> None:
    pump_ids = make_pump(hass, heads=2, head_entities=HEAD_V2)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]

    async def sent(program: dict[str, Any]) -> dict[str, Any]:
        pump_calls.calls.clear()
        await schedule.async_write(hass, pump, 2, program)
        # The service only: it starts the program itself
        assert len(pump_calls.calls) == 1
        return pump_calls.of("chihiros", "set_dosing_schedule")[0]

    assert await sent({"type": "single", "dd": 6, "time": 540, "days": [3, 1]}) == {
        "device_id": pump_ids["device_id"],
        "channel": 2,
        "mode": "single",
        "points": [{"start": "09:00", "ml": 6.0}],
        "weekdays": ["monday", "wednesday"],
        "daily_ml": 6.0,
        "active": True,
    }
    hourly = await sent({"type": "hourly", "dd": 10, "min": 5})
    assert hourly["mode"] == "auto"
    assert hourly["points"] == [{"start": "00:05", "ml": 0.42}]
    assert hourly["daily_ml"] == 10.0
    assert len(hourly["weekdays"]) == 7
    intervals = [{"st": 1200, "volume": 2}, {"st": 480, "volume": 1}]
    timer = await sent({"type": "timer", "intervals": intervals})
    assert timer["points"] == [
        {"start": "08:00", "ml": 1.0},
        {"start": "20:00", "ml": 2.0},
    ]
    assert timer["daily_ml"] == 3.0
    window = {"st": 600, "end": 720, "nd": 4}
    custom = await sent({"type": "custom", "dd": 8, "intervals": [window]})
    assert custom["mode"] == "free"
    assert custom["points"] == [{"start": "10:00", "end": "12:00", "count": 4}]
    # The assisted dosing keeps the days of the program it changes
    saved = {
        "type": "single",
        "frequency": 0b1010000,
        "daily_ml": 6.0,
        "points": [{"start_hour": 9, "start_minute": 0, "volume_ml": 6.0}],
    }
    switch = pump_ids["ids"][2]["schedule"]
    hass.states.async_set(switch, "on", {"saved_schedule": saved})
    pump_calls.calls.clear()
    await schedule.async_apply_dose(hass, pump, 2, 7.5)
    applied = pump_calls.of("chihiros", "set_dosing_schedule")[0]
    assert applied["points"] == [{"start": "09:00", "ml": 7.5}]
    assert applied["weekdays"] == ["monday", "wednesday"]


@pytest.mark.parametrize(
    ("program", "error"),
    [
        ({"type": "single", "dd": 0.1}, "at least 0.2 mL a day"),
        ({"type": "hourly", "dd": 4}, "24 hours"),
        ({"type": "timer", "intervals": []}, "1 to 2 doses"),
        (
            {
                "type": "timer",
                "intervals": [{"st": 1, "volume": 1}, {"st": 1, "volume": 2}],
            },
            "same time",
        ),
        (
            {
                "type": "timer",
                "intervals": [{"st": 1, "volume": 0.1}, {"st": 2, "volume": 1}],
            },
            "a dose",
        ),
        ({"type": "custom", "dd": 5, "intervals": []}, "1 to 2 periods"),
        (
            {
                "type": "custom",
                "dd": 5,
                "intervals": [{"st": 600, "end": 500, "nd": 2}],
            },
            "ends before",
        ),
        (
            {
                "type": "custom",
                "dd": 50,
                "intervals": [
                    {"st": 0, "end": 60, "nd": 20},
                    {"st": 100, "end": 200, "nd": 5},
                ],
            },
            "at most 24",
        ),
        (
            {"type": "custom", "dd": 1, "intervals": [{"st": 0, "end": 60, "nd": 10}]},
            "0.2 mL a dose",
        ),
    ],
)
async def test_programs_that_do_not_fit(
    hass: HomeAssistant, program: dict[str, Any], error: str
) -> None:
    pump_ids = make_pump(hass, heads=1)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    with pytest.raises(ValueError, match=error):
        schedule.validate(pump, 1, program)


# =============================================================================
# Entity and service
# =============================================================================


async def test_schedule_sensor_and_service(
    hass: HomeAssistant, pump_calls: PumpCalls, monkeypatch: pytest.MonkeyPatch
) -> None:
    pump_ids = make_sh1ftw_pump(hass, heads=1)
    device_id = pump_ids["device_id"]
    hass.states.async_set(pump_ids["ids"][1]["dosing_daily_ul"], "0")
    await start(hass, placed=device_id)
    sensor = reeftank_entity(hass, device_id, 1, "doser_schedule")
    state = state_of(hass, sensor)
    assert state.state == "none"
    assert state.attributes["integration"] == "sh1ftw"
    assert state.attributes["enabled"] is True
    assert state.attributes["capabilities"]["custom_max"] == 1
    assert state.attributes["channel"] == 1
    # Follows the program of its head
    set_plan(
        hass,
        pump_ids["ids"][1]["plan"],
        {"mode": "once", "weekdays": ["mon"], "doses": [{"time": "07:00", "ml": 2}]},
    )
    await hass.async_block_till_done()
    state = state_of(hass, sensor)
    assert state.state == "single"
    assert state.attributes["schedule"]["time"] == 420
    response = await hass.services.async_call(
        DOMAIN,
        "doser_schedule",
        {
            "device_id": device_id,
            "head": 1,
            "schedule": {"type": "single", "dd": 3, "time": 60},
        },
        blocking=True,
        return_response=True,
    )
    assert response == {
        "schedule": {
            "type": "single",
            "days": [1, 2, 3, 4, 5, 6, 7],
            "time": 60,
            "dd": 3.0,
        }
    }
    await hass.services.async_call(
        DOMAIN,
        "doser_schedule",
        {"device_id": device_id, "head": 1, "schedule": {"type": "single", "dd": 3}},
        blocking=True,
    )
    assert len(pump_calls.of("chihiros", "set_dosing_program")) == 2
    with pytest.raises(ServiceValidationError) as unknown:
        await hass.services.async_call(
            DOMAIN,
            "doser_schedule",
            {"device_id": device_id, "head": 3, "schedule": {}},
            blocking=True,
        )
    assert unknown.value.translation_key == "unknown_doser_head"
    with pytest.raises(ServiceValidationError) as invalid:
        await hass.services.async_call(
            DOMAIN,
            "doser_schedule",
            {"device_id": device_id, "head": 1, "schedule": {"type": "hourly"}},
            blocking=True,
        )
    assert invalid.value.translation_key == "invalid_doser_schedule"

    # The pump unreachable (its integration fails): a clear message
    async def unreachable(*_args: Any) -> None:
        raise RuntimeError("GATT Protocol Error")

    monkeypatch.setattr(chihiros, "_async_call", unreachable)
    with pytest.raises(HomeAssistantError) as failed:
        await hass.services.async_call(
            DOMAIN,
            "doser_schedule",
            {
                "device_id": device_id,
                "head": 1,
                "schedule": {"type": "single", "dd": 3},
            },
            blocking=True,
        )
    assert failed.value.translation_key == "doser_schedule_not_sent"
    assert failed.value.translation_placeholders == {"error": "GATT Protocol Error"}
    # A head added to the pump: the sensor of head 1 follows its new map
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    entry.runtime_data.dosers.regulator.pumps = {}
    entity = hass.data["entity_components"]["sensor"].get_entity(sensor)
    entity._on_change()
    assert entity._unsub_states is None
    assert entity.native_value == "none"
    assert entity.extra_state_attributes == {"channel": 1}
