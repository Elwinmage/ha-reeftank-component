"""A program set in the vendor's app: unknown to Home Assistant, told by the
doses the pump counts (doser/observed.py)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import pytest
from conftest import state_of
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from test_doser import make_pump, reeftank_entity, start

from custom_components.reeftank.doser import chihiros, schedule
from custom_components.reeftank.doser.observed import Observed

CAPS: dict[str, Any] = {
    "types": ["single", "hourly", "timer", "custom"],
    "timer_max": 4,
    "custom_max": 2,
}
# What TheMicDiet's schedule switch says when nothing was saved
NOTHING_SAVED = {"schedule_type": None, "saved_schedule": None}


def at(day: int, hour: int, minute: int = 0) -> datetime:
    """A time of December 2026 (the 14th is a Monday)."""
    return datetime(2026, 12, day, hour, minute)


def point(start: str, **more: Any) -> dict[str, Any]:
    """A work point as TheMicDiet's integration stores it."""
    hour, minute = start.split(":")
    return {
        "start_hour": int(hour),
        "start_minute": int(minute),
        "duration_minutes": 0,
        "number": 1,
        "volume_ml": 0,
        **more,
    }


# =============================================================================
# The doses seen
# =============================================================================


def test_single_dose_is_observed() -> None:
    seen = Observed()
    assert seen.record(at(14, 0, 3), 0.0, gap=False)
    assert not seen.seen(at(14, 1).date())
    assert seen.record(at(14, 9, 3), 5.0, gap=False)
    assert seen.seen(at(14, 10).date())
    # The day is not over
    assert seen.program(at(14, 10).date(), CAPS) is None
    # Nothing new, a rounding, a counter that goes back
    assert not seen.record(at(14, 9, 8), 5.0, gap=False)
    assert not seen.record(at(14, 9, 13), 5.02, gap=False)
    assert not seen.record(at(14, 9, 18), 4.0, gap=False)
    # Just after midnight: still the counter of the day before
    assert not seen.record(at(15, 0, 2), 5.0, gap=False)
    program = {"type": "single", "dd": 5.0, "days": [1], "time": 540}
    assert seen.program(at(15, 1).date(), CAPS) == program
    # Nor a manual dose left in the counter after a day without program
    idle = Observed()
    idle.record(at(14, 8), 0.0, gap=False)
    assert not idle.record(at(15, 0, 0), 2.0, gap=False)
    # Only the days a dose was seen on
    seen.record(at(15, 0, 7), 0.0, gap=False)
    seen.record(at(16, 0, 7), 0.0, gap=False)
    seen.record(at(16, 9, 1), 5.0, gap=False)
    assert seen.program(at(17, 1).date(), CAPS) == {**program, "days": [1, 3]}
    # Kept through a restart, forgotten after a week
    assert Observed.from_dict(seen.as_dict()) == seen
    assert Observed.from_dict(None) == Observed()
    assert not seen.seen(at(24, 1).date())
    seen.record(at(24, 0, 20), 0.0, gap=False)
    assert list(seen.days) == ["2026-12-24"]


def test_unseen_doses_give_no_time() -> None:
    seen = Observed()
    # Start-up in the middle of the day: when was it dosed?
    seen.record(at(14, 15), 5.0, gap=True)
    assert seen.seen(at(14, 15).date())
    assert seen.program(at(15, 1).date(), CAPS) is None
    # Start-up, nothing dosed yet, then the pump out of reach for a dose
    seen.record(at(15, 1), 0.0, gap=True)
    seen.record(at(15, 9), 2.0, gap=False)
    assert seen.program(at(16, 1).date(), CAPS) is not None
    seen.record(at(15, 20), 4.0, gap=True)
    assert seen.program(at(16, 1).date(), CAPS) is None


def day_of(doses: list[tuple[int, float]]) -> Observed:
    seen = Observed()
    total = 0.0
    seen.record(at(14, 0, 0), 0.0, gap=False)
    for minute, volume in doses:
        total += volume
        seen.record(at(14, minute // 60, minute % 60), total, gap=False)
    return seen


def test_several_doses_are_observed() -> None:
    today = at(15, 1).date()
    # A dose cut in two by a reading is one dose
    assert day_of([(483, 1.5), (488, 0.5), (1200, 3.0)]).program(today, CAPS) == {
        "type": "timer",
        "dd": 5.0,
        "days": [1],
        "intervals": [{"st": 480, "volume": 2.0}, {"st": 1200, "volume": 3.0}],
    }
    hourly = day_of([(hour * 60 + 16, 0.5) for hour in range(24)])
    assert hourly.program(today, CAPS) == {
        "type": "hourly",
        "dd": 12.0,
        "days": [1],
        "min": 15,
    }
    # No 24 hours on this integration, more doses than a timer takes
    caps = {"types": ["single", "timer", "custom"], "timer_max": 4}
    spread = hourly.program(today, caps)
    assert spread is not None and spread["type"] == "custom"
    assert spread["intervals"] == [{"st": 15, "end": 1395, "nd": 24}]


# =============================================================================
# The program saved by TheMicDiet's integration
# =============================================================================


@pytest.mark.parametrize(
    ("saved", "expected"),
    [
        (None, {"type": None, "dd": 0.0}),
        ({"type": "single", "points": []}, {"type": None, "dd": 0.0}),
        (
            {"type": "single", "daily_ml": 6, "points": [point("09:30")]},
            {"type": "single", "dd": 6.0, "time": 570},
        ),
        (
            {"type": "auto", "daily_ml": 24, "points": [point("00:15")]},
            {"type": "hourly", "dd": 24.0, "min": 15},
        ),
        (
            {
                "type": "timer",
                "daily_ml": 5,
                "points": [
                    point("20:00", volume_ml=3),
                    point("08:00", volume_ml=2),
                ],
            },
            {
                "type": "timer",
                "dd": 5.0,
                "intervals": [{"st": 480, "volume": 2.0}, {"st": 1200, "volume": 3.0}],
            },
        ),
        (
            {
                "type": "free",
                "daily_ml": 8,
                "points": [point("10:00", duration_minutes=120, number=4)],
            },
            {
                "type": "custom",
                "dd": 8.0,
                "intervals": [{"st": 600, "end": 720, "nd": 4}],
            },
        ),
    ],
)
async def test_saved_program_not_the_draft(
    hass: HomeAssistant, saved: dict[str, Any] | None, expected: dict[str, Any]
) -> None:
    pump_ids = make_pump(hass, heads=1)
    pump = chihiros.find_pumps(hass)[pump_ids["device_id"]]
    switch = pump_ids["ids"][1]["schedule"]
    # The editor of the head says a single dose of 10 mL: a draft
    hass.states.async_set(switch, "on", {"saved_schedule": saved})
    everyday = [1, 2, 3, 4, 5, 6, 7]
    assert schedule.read(hass, pump, 1) == {**expected, "days": everyday}
    if saved and saved["points"]:
        saved = {**saved, "days": "weekend"}
        hass.states.async_set(switch, "on", {"saved_schedule": saved})
        assert schedule.read(hass, pump, 1)["days"] == [6, 7]


# =============================================================================
# On the pump
# =============================================================================


async def test_program_of_the_app(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    await hass.config.async_set_time_zone("UTC")
    freezer.move_to("2026-12-14 12:00:00+00:00")
    pump_ids = make_pump(hass, heads=1)
    device_id, ids = pump_ids["device_id"], pump_ids["ids"][1]
    counter, manual = ids["dose_use_in_day_ul"], ids["dosed_today"]
    hass.states.async_set(ids["schedule"], "off", NOTHING_SAVED)
    hass.states.async_set(counter, "0", {"source": "pump"})
    entry = await start(hass, placed=device_id)
    regulator = entry.runtime_data.dosers.regulator
    program = reeftank_entity(hass, device_id, 1, "doser_schedule")
    dose = reeftank_entity(hass, device_id, 1, "doser_daily_dose")
    assert state_of(hass, program).state == "none"
    assert state_of(hass, dose).state == "0.0"

    async def reads(when: str, volume: str, source: str = "pump") -> None:
        freezer.move_to(f"2026-12-{when}:00+00:00")
        hass.states.async_set(counter, volume, {"source": source})
        await hass.async_block_till_done()

    # A manual dose of Home Assistant is not the program
    hass.states.async_set(manual, "2.0")
    await reads("14 13:00", "2.0")
    assert state_of(hass, program).state == "none"
    # A dose Home Assistant did not ask for
    await reads("14 14:02", "7.0")
    state = state_of(hass, program)
    assert state.state == "external"
    assert state.attributes["external"] is True
    assert state.attributes["observed"] is None
    assert state.attributes["schedule"]["type"] is None
    assert state_of(hass, dose).state == "unknown"
    assert state_of(hass, dose).attributes["estimated"] is True
    assert regulator.current_dose(device_id, 1) == 0.0
    # Midnight: the day is known
    freezer.move_to("2026-12-15 00:00:05+00:00")
    hass.states.async_set(manual, "0")
    await reads("15 00:20", "0")
    state = state_of(hass, program)
    assert state.attributes["observed"] == {
        "type": "single",
        "dd": 5.0,
        "days": [1],
        "time": 840,
    }
    assert state_of(hass, dose).state == "5.0"
    assert regulator.current_dose(device_id, 1) == 5.0
    # It is not Home Assistant's to change
    pump = regulator.pumps[device_id]
    with pytest.raises(ValueError, match="no program sent from Home Assistant"):
        await schedule.async_apply_dose(hass, pump, 1, 6.0)
    # Out of reach (or counted by Home Assistant itself): the time is lost
    await reads("15 10:00", "0", source="home_assistant")
    await reads("15 15:00", "5.0")
    today = dt_util.now().date().isoformat()
    observed = regulator.head_state(device_id, 1).observed
    assert observed.days[today].whole is False
    # A program saved from Home Assistant replaces it
    saved = {"type": "single", "daily_ml": 6, "points": [point("09:30")]}
    hass.states.async_set(ids["schedule"], "on", {"saved_schedule": saved})
    await reads("15 16:00", "6.0")
    state = state_of(hass, program)
    assert state.state == "single" and state.attributes["external"] is False
    assert state_of(hass, dose).state == "6.0"
    assert regulator.head_state(device_id, 1).observed.days == {}
    await reads("15 17:00", "7.0")
    assert regulator.daily_dose("unknown", 1) is None
    # The counter removed: nothing to read
    assert (
        chihiros.program_dosed_today(hass, chihiros.ChihirosPump("d", "n", "m"), 1)
        is None
    )


async def test_mode_reported_by_a_legacy_pump(hass: HomeAssistant) -> None:
    pump_ids = make_pump(hass, heads=1)
    device_id, ids = pump_ids["device_id"], pump_ids["ids"][1]
    hass.states.async_set(ids["schedule"], "off", NOTHING_SAVED)
    entry = await start(hass, placed=device_id)
    regulator = entry.runtime_data.dosers.regulator
    # 4 mL dosed today, not by Home Assistant
    assert regulator.external(device_id, 1)
    regulator.pumps[device_id].heads[1]["pump_schedule_mode"] = "sensor.mode"
    hass.states.async_set("sensor.mode", "inactive")
    assert not regulator.external(device_id, 1)
    regulator.head_state(device_id, 1).observed = Observed()
    hass.states.async_set("sensor.mode", "unknown")
    assert not regulator.external(device_id, 1)
    # It says the head is programmed before any dose
    hass.states.async_set("sensor.mode", "timer")
    assert regulator.external(device_id, 1)
