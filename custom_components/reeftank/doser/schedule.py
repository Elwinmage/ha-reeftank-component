"""The program of a Chihiros head, in one shape whatever its integration.

The shape is the ReefDose one (the ``schedule`` of a Red Sea head), so that
ha-reef-card edits it with the ReefDose editor:

- ``type``: ``single`` (one dose a day at ``time``), ``hourly`` (the daily
  dose split into 24 hourly doses at minute ``min``), ``timer`` (``intervals``
  of ``{st, volume}``), ``custom`` (``intervals`` of ``{st, end, nd}``: the
  pump spreads the daily dose over ``nd`` doses between ``st`` and ``end``),
  or None when the head has no program;
- ``dd``: the daily dose (mL), the sum of the volumes for a timer;
- ``days``: the days it doses, 1 (Monday) to 7 (Sunday);
- times in minutes of the day.

What each integration can program is told by ``capabilities``. Reading and
writing follow its own way: the ``set_dosing_schedule`` service and the
attributes of the schedule switch (TheMicDiet; before 2.0.0, its schedule
editor entities and their "save schedule" button), the ``set_dosing_program`` service and the
"program" sensor (SH1FT-W).

A pump cannot be asked for its program: what is read here is the last one
Home Assistant sent. One set in the vendor's app is not known (``type`` None);
what the pump doses then tells about it (observed.py).
"""

from __future__ import annotations

from typing import Any, Final

from homeassistant.core import HomeAssistant

from . import chihiros
from .chihiros import (
    MAP_PLAN,
    SH1FTW,
    TK_SCHEDULE,
    V1_DAILY_DOSE,
    V1_DOSE_TIME,
    V1_HOURLY_MINUTE,
    V1_SCHEDULE_DAYS,
    V1_SCHEDULE_SAVE,
    V1_SCHEDULE_TYPE,
    V1_TIMER_TIME,
    V1_TIMER_VOLUME,
    V1_WINDOW_COUNT,
    V1_WINDOW_END,
    V1_WINDOW_START,
    ChihirosPump,
    read_number,
    read_state,
)

SINGLE: Final = "single"
HOURLY: Final = "hourly"
TIMER: Final = "timer"
CUSTOM: Final = "custom"
TYPES: Final = (SINGLE, HOURLY, TIMER, CUSTOM)

EVERY_DAY: Final = [1, 2, 3, 4, 5, 6, 7]
_DAY_NAMES: Final = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)
# Day options of TheMicDiet's select that are not a list of day names
_DAY_PRESETS: Final = {
    "everyday": EVERY_DAY,
    "weekdays": [1, 2, 3, 4, 5],
    "weekend": [6, 7],
    "mon_wed_fri": [1, 3, 5],
    "tue_thu_sat": [2, 4, 6],
}

# TheMicDiet's schedule types <-> ours
THEMICDIET_TYPES: Final = {
    "single": SINGLE,
    "auto": HOURLY,
    "timer": TIMER,
    "free": CUSTOM,
}
# SH1FT-W's program modes <-> ours ("daily": doses at times, every day)
_SH1FTW_TYPES: Final = {
    "once": SINGLE,
    "daily": TIMER,
    "timer": TIMER,
    "spread": CUSTOM,
}
_SH1FTW_MODES: Final = {SINGLE: "once", TIMER: "timer", CUSTOM: "spread"}

# Limits of the app, shared by the pumps
MIN_DOSE_ML: Final = 0.2
MAX_DOSES_PER_DAY: Final = 24
# What the schedule editor of TheMicDiet's card holds: its service takes more,
# but the program could then no longer be edited there
THEMICDIET_TIMER_MAX: Final = 4
THEMICDIET_WINDOWS_MAX: Final = 2


# =============================================================================
# Days and times
# =============================================================================


def days_of_option(option: str | None) -> list[int] | None:
    """Days of an option of TheMicDiet's day select, None when unknown."""
    if option is None:
        return None
    if option in _DAY_PRESETS:
        return list(_DAY_PRESETS[option])
    names = option.split("_")
    if not names or any(name not in _DAY_NAMES for name in names):
        return None
    return sorted({_DAY_NAMES.index(name) + 1 for name in names})


def days_of_mask(mask: Any) -> list[int] | None:
    """Days of TheMicDiet's weekday mask (Monday 64 ... Sunday 1), None when
    it is not one."""
    if not isinstance(mask, int) or not 1 <= mask <= 127:
        return None
    return [day for day in EVERY_DAY if mask & (1 << (7 - day))]


def option_of_days(days: list[int], options: list[str]) -> str:
    """The option of TheMicDiet's day select for some days.

    @raise ValueError: no option names these days
    """
    wanted = sorted(set(days)) or EVERY_DAY
    for option in options:
        if days_of_option(option) == wanted:
            return option
    raise ValueError(f"no day option for {wanted}")


def minutes(value: Any) -> int | None:
    """Minutes of the day of "HH:MM[:SS]", None when it is not a time."""
    parts = str(value or "").split(":")
    if len(parts) < 2 or not parts[0].isdigit() or not parts[1].isdigit():
        return None
    hour, minute = int(parts[0]), int(parts[1])
    if hour > 23 or minute > 59:
        return None
    return hour * 60 + minute


def hhmm(value: int) -> str:
    """ "HH:MM" of minutes of the day."""
    value = max(0, min(24 * 60 - 1, int(value)))
    return f"{value // 60:02d}:{value % 60:02d}"


# =============================================================================
# What a pump can program
# =============================================================================


def capabilities(pump: ChihirosPump, head: int) -> dict[str, Any]:
    """The program types a head takes, and how many intervals."""
    if pump.profile is SH1FTW:
        return {
            "types": [SINGLE, TIMER, CUSTOM],
            "timer_max": MAX_DOSES_PER_DAY,
            "custom_max": 1,
            "min_dose": MIN_DOSE_ML,
        }
    if not pump.has_editor(head):
        return {
            "types": list(TYPES),
            "timer_max": THEMICDIET_TIMER_MAX,
            "custom_max": THEMICDIET_WINDOWS_MAX,
            "min_dose": MIN_DOSE_ML,
        }
    return {
        "types": list(TYPES),
        "timer_max": len(pump.slots(head, V1_TIMER_VOLUME)),
        "custom_max": len(pump.slots(head, V1_WINDOW_COUNT)),
        "min_dose": MIN_DOSE_ML,
    }


# =============================================================================
# Reading
# =============================================================================


def running(hass: HomeAssistant, pump: ChihirosPump, head: int) -> bool:
    """Whether the program of a head runs (its switch is on)."""
    state = read_state(hass, pump.entity(head, TK_SCHEDULE))
    return state is not None and state.state == "on"


def read(hass: HomeAssistant, pump: ChihirosPump, head: int) -> dict[str, Any]:
    """The program Home Assistant sent to a head (``type`` None: none)."""
    if pump.profile is SH1FTW:
        return _read_sh1ftw(hass, pump, head)
    return _read_themicdiet(hass, pump, head)


def _empty() -> dict[str, Any]:
    return {"type": None, "dd": 0.0, "days": list(EVERY_DAY)}


def _saved_themicdiet(saved: Any) -> dict[str, Any]:
    """The program accepted by the pump, from the schedule switch."""
    program = dict(saved or {})
    kind = THEMICDIET_TYPES.get(str(program.get("type")))
    points = [
        (int(p["start_hour"]) * 60 + int(p["start_minute"]), p)
        for p in program.get("points") or []
    ]
    if kind is None or not points:
        return _empty()
    points.sort(key=lambda point: point[0])
    first = points[0][0]
    schedule: dict[str, Any] = {
        "type": kind,
        "dd": float(program.get("daily_ml") or 0),
        # A mask since 2.0.0, an option of the day select before
        "days": days_of_mask(program.get("frequency"))
        or days_of_option(program.get("days"))
        or list(EVERY_DAY),
    }
    if kind == SINGLE:
        schedule["time"] = first
    elif kind == HOURLY:
        schedule["min"] = first % 60
    elif kind == TIMER:
        schedule["intervals"] = [
            {"st": st, "volume": float(p["volume_ml"])} for st, p in points
        ]
    else:
        schedule["intervals"] = [
            {"st": st, "end": st + int(p["duration_minutes"]), "nd": int(p["number"])}
            for st, p in points
        ]
    return schedule


def _read_themicdiet(
    hass: HomeAssistant, pump: ChihirosPump, head: int
) -> dict[str, Any]:
    # The editor entities hold a draft: with nothing saved they show their
    # defaults (1 mL at 09:00), which the pump does not dose
    switch = read_state(hass, pump.entity(head, TK_SCHEDULE))
    if switch is not None and "saved_schedule" in switch.attributes:
        return _saved_themicdiet(switch.attributes["saved_schedule"])
    # Older versions of the integration: the editor is all there is
    type_state = read_state(hass, pump.entity(head, V1_SCHEDULE_TYPE))
    kind = THEMICDIET_TYPES.get(type_state.state) if type_state else None
    if kind is None:
        return _empty()
    days_state = read_state(hass, pump.entity(head, V1_SCHEDULE_DAYS))
    days = days_of_option(days_state.state if days_state else None) or EVERY_DAY
    daily = read_number(hass, pump.entity(head, V1_DAILY_DOSE)) or 0.0
    schedule: dict[str, Any] = {"type": kind, "dd": daily, "days": days}
    if kind == SINGLE:
        state = read_state(hass, pump.entity(head, V1_DOSE_TIME))
        schedule["time"] = minutes(state.state if state else None) or 0
    elif kind == HOURLY:
        schedule["min"] = int(
            read_number(hass, pump.entity(head, V1_HOURLY_MINUTE)) or 0
        )
    elif kind == TIMER:
        intervals = []
        for slot, entity_id in pump.numbered(head, V1_TIMER_VOLUME):
            volume = read_number(hass, entity_id) or 0.0
            at = read_state(hass, pump.entity(head, f"{V1_TIMER_TIME}_{slot}"))
            start = minutes(at.state if at else None)
            if volume > 0 and start is not None:
                intervals.append({"st": start, "volume": volume})
        schedule["intervals"] = sorted(intervals, key=lambda i: i["st"])
        schedule["dd"] = round(sum(i["volume"] for i in intervals), 3)
    else:
        intervals = []
        for slot, entity_id in pump.numbered(head, V1_WINDOW_COUNT):
            count = int(read_number(hass, entity_id) or 0)
            start = read_state(hass, pump.entity(head, f"{V1_WINDOW_START}_{slot}"))
            end = read_state(hass, pump.entity(head, f"{V1_WINDOW_END}_{slot}"))
            st = minutes(start.state if start else None)
            en = minutes(end.state if end else None)
            if count > 0 and st is not None and en is not None:
                intervals.append({"st": st, "end": en, "nd": count})
        schedule["intervals"] = sorted(intervals, key=lambda i: i["st"])
    return schedule


def _read_sh1ftw(hass: HomeAssistant, pump: ChihirosPump, head: int) -> dict[str, Any]:
    state = read_state(hass, pump.entity(head, MAP_PLAN))
    plan = dict(state.attributes) if state is not None else {}
    kind = _SH1FTW_TYPES.get(str(plan.get("mode")))
    if kind is None:
        return _empty()
    weekdays = [str(day)[:3] for day in plan.get("weekdays") or []]
    days = sorted({i + 1 for i, name in enumerate(_DAY_NAMES) if name[:3] in weekdays})
    schedule: dict[str, Any] = {"type": kind, "dd": 0.0, "days": days or EVERY_DAY}
    if kind == CUSTOM:
        spread = plan.get("spread") or {}
        start = minutes(spread.get("start")) or 0
        schedule["dd"] = float(spread.get("ml_per_day") or 0)
        schedule["intervals"] = [
            {
                "st": start,
                "end": start + int(spread.get("minutes") or 0),
                "nd": int(spread.get("count") or 0),
            }
        ]
        return schedule
    doses = [
        {"st": at, "volume": float(dose.get("ml") or 0)}
        for dose in plan.get("doses") or []
        if (at := minutes(dose.get("time"))) is not None
    ]
    doses.sort(key=lambda d: d["st"])
    schedule["dd"] = round(sum(d["volume"] for d in doses), 3)
    if kind == SINGLE and len(doses) == 1:
        schedule["time"] = doses[0]["st"]
    else:
        schedule["type"] = TIMER
        schedule["intervals"] = doses
    return schedule


def current_dose(hass: HomeAssistant, pump: ChihirosPump, head: int) -> float:
    """Daily dose the program of a head doses (mL/day), 0 when stopped."""
    if not running(hass, pump, head):
        return 0.0
    schedule = read(hass, pump, head)
    return 0.0 if schedule["type"] is None else float(schedule["dd"])


# =============================================================================
# Writing
# =============================================================================


def scaled_slots(volumes: list[float], dose: float, step: float = 0.1) -> list[float]:
    """Timer slot volumes rescaled to total ``dose``, at the pump's step.

    The slots keep their share of the day; the rounding is put on the
    largest one so the total is exact. Empty slots stay empty.

    @raise ValueError: no slot holds a volume to rescale
    """
    total = sum(volumes)
    if total <= 0:
        raise ValueError("the timer program has no dose to rescale")
    scaled = [round(round(v * dose / total / step) * step, 1) for v in volumes]
    if dose > 0:
        largest = max(range(len(scaled)), key=lambda i: scaled[i])
        scaled[largest] = round(scaled[largest] + dose - sum(scaled), 1)
    return scaled


def validate(pump: ChihirosPump, head: int, schedule: dict[str, Any]) -> dict[str, Any]:
    """A program checked against what the head takes, normalised.

    @raise ValueError: a type the integration has not, too many intervals,
        a dose under the pump's minimum
    """
    caps = capabilities(pump, head)
    kind = schedule.get("type")
    if kind not in caps["types"]:
        raise ValueError(f"{pump.name}: head {head} takes no {kind} program")
    days = sorted(
        {int(d) for d in schedule.get("days") or EVERY_DAY if 1 <= int(d) <= 7}
    )
    out: dict[str, Any] = {"type": kind, "days": days or list(EVERY_DAY)}
    daily = round(float(schedule.get("dd") or 0), 1)
    if kind == SINGLE:
        out["time"] = int(schedule.get("time") or 0)
    elif kind == HOURLY:
        out["min"] = max(0, min(59, int(schedule.get("min") or 0)))
        if daily / 24 < MIN_DOSE_ML:
            raise ValueError(
                f"24 hours: at least {MIN_DOSE_ML * 24:.1f} mL a day ({MIN_DOSE_ML} mL a dose)"
            )
    elif kind == TIMER:
        intervals = [
            {"st": int(i["st"]), "volume": round(float(i["volume"]), 1)}
            for i in schedule.get("intervals") or []
            if float(i.get("volume") or 0) > 0
        ]
        if not intervals or len(intervals) > caps["timer_max"]:
            raise ValueError(f"timer: 1 to {caps['timer_max']} doses")
        if len({i["st"] for i in intervals}) != len(intervals):
            raise ValueError("timer: two doses at the same time")
        out["intervals"] = sorted(intervals, key=lambda i: i["st"])
        daily = round(sum(i["volume"] for i in intervals), 1)
    else:
        intervals = [
            {"st": int(i["st"]), "end": int(i["end"]), "nd": int(i["nd"])}
            for i in schedule.get("intervals") or []
            if int(i.get("nd") or 0) > 0
        ]
        if not intervals or len(intervals) > caps["custom_max"]:
            raise ValueError(f"custom: 1 to {caps['custom_max']} periods")
        if any(i["end"] <= i["st"] for i in intervals):
            raise ValueError("custom: a period ends before it starts")
        doses = sum(i["nd"] for i in intervals)
        if doses > MAX_DOSES_PER_DAY:
            raise ValueError(f"custom: at most {MAX_DOSES_PER_DAY} doses a day")
        if daily / doses < MIN_DOSE_ML:
            raise ValueError(f"custom: at least {MIN_DOSE_ML} mL a dose")
        out["intervals"] = sorted(intervals, key=lambda i: i["st"])
    if daily < MIN_DOSE_ML:
        raise ValueError(f"at least {MIN_DOSE_ML} mL a day")
    if kind == TIMER and any(i["volume"] < MIN_DOSE_ML for i in out["intervals"]):
        raise ValueError(f"timer: at least {MIN_DOSE_ML} mL a dose")
    out["dd"] = daily
    return out


async def async_write(
    hass: HomeAssistant, pump: ChihirosPump, head: int, schedule: dict[str, Any]
) -> dict[str, Any]:
    """Send a program to a head (and start it); the program sent.

    @raise ValueError: the program does not fit the head, an entity is missing
    """
    checked = validate(pump, head, schedule)
    if pump.profile is SH1FTW:
        await _write_sh1ftw(hass, pump, head, checked)
    elif pump.has_editor(head):
        await _write_themicdiet_editor(hass, pump, head, checked)
    else:
        await _write_themicdiet(hass, pump, head, checked)
    return checked


async def _set(
    hass: HomeAssistant, domain: str, entity_id: str | None, **data: Any
) -> None:
    if entity_id is None:
        raise ValueError(f"no {domain} entity to set")
    service = {
        "select": "select_option",
        "number": "set_value",
        "time": "set_value",
        "button": "press",
        "switch": "turn_on",
    }[domain]
    await chihiros._async_call(hass, domain, service, {"entity_id": entity_id, **data})


async def _write_themicdiet(
    hass: HomeAssistant, pump: ChihirosPump, head: int, s: dict[str, Any]
) -> None:
    """Call the ``set_dosing_schedule`` service (TheMicDiet's 2.0.0 and later),
    which also starts the program."""
    points: list[dict[str, Any]]
    if s["type"] == SINGLE:
        points = [{"start": hhmm(s["time"]), "ml": s["dd"]}]
    elif s["type"] == HOURLY:
        # One point: the first hour, with the volume of each dose
        points = [{"start": hhmm(s["min"]), "ml": round(s["dd"] / 24, 2)}]
    elif s["type"] == TIMER:
        points = [{"start": hhmm(i["st"]), "ml": i["volume"]} for i in s["intervals"]]
    else:
        points = [
            {"start": hhmm(i["st"]), "end": hhmm(i["end"]), "count": i["nd"]}
            for i in s["intervals"]
        ]
    data: dict[str, Any] = {
        "device_id": pump.device_id,
        "channel": head,
        "mode": next(k for k, v in THEMICDIET_TYPES.items() if v == s["type"]),
        "points": points,
        "weekdays": [_DAY_NAMES[d - 1] for d in s["days"]],
        "daily_ml": s["dd"],
        "active": True,
    }
    await chihiros._async_call(hass, chihiros.DOMAIN, "set_dosing_schedule", data)


async def _write_themicdiet_editor(
    hass: HomeAssistant, pump: ChihirosPump, head: int, s: dict[str, Any]
) -> None:
    """Fill the schedule editor of the head and press "save schedule"
    (TheMicDiet's before 2.0.0)."""
    entity = pump.entity
    option = next(k for k, v in THEMICDIET_TYPES.items() if v == s["type"])
    await _set(hass, "select", entity(head, V1_SCHEDULE_TYPE), option=option)
    days_entity = entity(head, V1_SCHEDULE_DAYS)
    days_state = read_state(hass, days_entity)
    options = list((days_state.attributes if days_state else {}).get("options") or [])
    await _set(hass, "select", days_entity, option=option_of_days(s["days"], options))
    if s["type"] != TIMER:
        await _set(hass, "number", entity(head, V1_DAILY_DOSE), value=s["dd"])
    if s["type"] == SINGLE:
        await _set(
            hass, "time", entity(head, V1_DOSE_TIME), time=f"{hhmm(s['time'])}:00"
        )
    elif s["type"] == HOURLY:
        await _set(hass, "number", entity(head, V1_HOURLY_MINUTE), value=s["min"])
    elif s["type"] == TIMER:
        intervals = s["intervals"]
        for index, (slot, volume_id) in enumerate(pump.numbered(head, V1_TIMER_VOLUME)):
            if index < len(intervals):
                at = f"{hhmm(intervals[index]['st'])}:00"
                await _set(
                    hass, "time", entity(head, f"{V1_TIMER_TIME}_{slot}"), time=at
                )
                await _set(hass, "number", volume_id, value=intervals[index]["volume"])
            else:
                await _set(hass, "number", volume_id, value=0)
    else:
        intervals = s["intervals"]
        for index, (slot, count_id) in enumerate(pump.numbered(head, V1_WINDOW_COUNT)):
            if index < len(intervals):
                window = intervals[index]
                start = f"{hhmm(window['st'])}:00"
                end = f"{hhmm(window['end'])}:00"
                await _set(
                    hass, "time", entity(head, f"{V1_WINDOW_START}_{slot}"), time=start
                )
                await _set(
                    hass, "time", entity(head, f"{V1_WINDOW_END}_{slot}"), time=end
                )
                await _set(hass, "number", count_id, value=window["nd"])
            else:
                await _set(hass, "number", count_id, value=0)
    await _set(hass, "button", entity(head, V1_SCHEDULE_SAVE))
    if not running(hass, pump, head):
        await _set(hass, "switch", entity(head, TK_SCHEDULE))


async def _write_sh1ftw(
    hass: HomeAssistant, pump: ChihirosPump, head: int, s: dict[str, Any]
) -> None:
    """Call the ``set_dosing_program`` service of the integration."""
    data: dict[str, Any] = {
        "device_id": pump.device_id,
        "pump": head,
        "mode": _SH1FTW_MODES[s["type"]],
        "weekdays": [_DAY_NAMES[d - 1][:3] for d in s["days"]],
    }
    if s["type"] == SINGLE:
        data["doses"] = [{"time": hhmm(s["time"]), "ml": s["dd"]}]
    elif s["type"] == TIMER:
        data["doses"] = [
            {"time": hhmm(i["st"]), "ml": i["volume"]} for i in s["intervals"]
        ]
    else:
        window = s["intervals"][0]
        data.update(
            start=hhmm(window["st"]),
            duration=window["end"] - window["st"],
            count=window["nd"],
            daily_ml=s["dd"],
        )
    await chihiros._async_call(hass, chihiros.DOMAIN, "set_dosing_program", data)


async def async_apply_dose(
    hass: HomeAssistant, pump: ChihirosPump, head: int, dose: float
) -> None:
    """Program a new daily dose on a head, keeping its program.

    A timer keeps its times, its volumes rescaled; the others their daily
    dose changed.

    @raise ValueError: the head has no program, or the dose does not fit it
    """
    schedule = read(hass, pump, head)
    if schedule["type"] is None:
        raise ValueError(
            f"{pump.name}: head {head} has no program sent from Home Assistant "
            "to change: save one first"
        )
    if schedule["type"] == TIMER:
        volumes = [i["volume"] for i in schedule["intervals"]]
        schedule["intervals"] = [
            {**i, "volume": v}
            for i, v in zip(
                schedule["intervals"], scaled_slots(volumes, dose), strict=True
            )
        ]
    schedule["dd"] = dose
    await async_write(hass, pump, head, schedule)
