"""What a head doses when its program was not sent by Home Assistant.

A Chihiros pump cannot be asked for its program: a program set in the vendor's
app is unknown to both chihiros integrations. What the pump does give is its
"dosed today" counter, read every few minutes. Each rise of the counter that
is not a manual dose of Home Assistant is a dose of that program: written down
here, they tell that the head is programmed elsewhere and, after a whole day,
give an estimate of the program (times to a few minutes).

An estimate only: a manual dose made from the app looks the same, and only the
days a dose was seen on are given (a weekly program must not be taken for a
daily one).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any, Final

from .regulation_core import as_dict, as_list

# Days kept, and looked at for the estimate
WINDOW_DAYS: Final = 7
# Smaller rises are rounding (mL)
MIN_RISE_ML: Final = 0.05
# The counter is read every 5 minutes: the times are given to that step, and
# a dose cut in two by a reading is one dose
STEP_MIN: Final = 5
# After midnight, how long the counter may still be the one of the day before
LATE_RESET_MIN: Final = 15
DOSES_MAX: Final = 24


@dataclass
class ObservedDay:
    """Doses seen on a day."""

    # Every dose of the day was seen when it was made
    whole: bool = True
    # Volume dosed by the program (mL), with the doses whose time is unknown
    total: float = 0.0
    doses: list[dict[str, float]] = field(default_factory=list[dict[str, float]])

    @classmethod
    def from_dict(cls, raw: Any) -> ObservedDay:
        data = as_dict(raw) or {}
        return cls(
            whole=bool(data.get("whole")),
            total=float(data.get("total") or 0),
            doses=[
                {"st": int(dose["st"]), "volume": float(dose["volume"])}
                for dose in as_list(data.get("doses"))
            ],
        )

    def as_dict(self) -> dict[str, Any]:
        return {"whole": self.whole, "total": self.total, "doses": list(self.doses)}


@dataclass
class Observed:
    """The doses of a head over the last days, by ISO date."""

    days: dict[str, ObservedDay] = field(default_factory=dict[str, ObservedDay])

    @classmethod
    def from_dict(cls, raw: Any) -> Observed:
        return cls(
            {
                str(day): ObservedDay.from_dict(value)
                for day, value in (as_dict(raw) or {}).items()
            }
        )

    def as_dict(self) -> dict[str, Any]:
        return {day: value.as_dict() for day, value in self.days.items()}

    def record(self, now: datetime, counter: float, gap: bool) -> bool:
        """The counter of the day was read; whether something new was seen.

        @param now: local time of the reading
        @param counter: volume dosed today, without the manual doses (mL)
        @param gap: the counter was not followed just before (start-up, pump
            out of reach): the time of a rise is then unknown
        """
        key = now.date().isoformat()
        minute = now.hour * 60 + now.minute
        day = self.days.get(key)
        if day is None:
            # Home Assistant's count of the manual doses starts over at
            # midnight, the pump's counter shows it at its next reading
            before = self.days.get((now.date() - timedelta(days=1)).isoformat())
            if (
                before is not None
                and counter >= max(before.total, MIN_RISE_ML)
                and minute < LATE_RESET_MIN
            ):
                return False
            day = self.days[key] = ObservedDay()
            limit = (now.date() - timedelta(days=WINDOW_DAYS)).isoformat()
            self.days = {k: v for k, v in self.days.items() if k >= limit}
            changed = True
        else:
            changed = False
        rise = counter - day.total
        if rise < MIN_RISE_ML:
            return changed
        day.total = round(counter, 3)
        if gap:
            day.whole = False
            return True
        start = minute - minute % STEP_MIN
        if day.doses and start - day.doses[-1]["st"] <= STEP_MIN:
            day.doses[-1]["volume"] = round(day.doses[-1]["volume"] + rise, 3)
        else:
            day.doses.append({"st": start, "volume": round(rise, 3)})
        return True

    def _dosed(self, today: date) -> dict[str, ObservedDay]:
        limit = (today - timedelta(days=WINDOW_DAYS)).isoformat()
        return {k: v for k, v in self.days.items() if k >= limit and v.total > 0}

    def seen(self, today: date) -> bool:
        """Whether the head dosed by itself in the last days."""
        return bool(self._dosed(today))

    def program(self, today: date, caps: dict[str, Any]) -> dict[str, Any] | None:
        """The program the last whole day looks like, in the shape of
        schedule.py; None before a whole day was seen.

        @param caps: what the head takes (schedule.capabilities)
        """
        dosed = self._dosed(today)
        whole = [k for k, v in dosed.items() if v.whole and k < today.isoformat()]
        if not whole:
            return None
        doses = self.days[max(whole)].doses
        volumes = [round(dose["volume"], 1) for dose in doses]
        out: dict[str, Any] = {
            "type": "single",
            "dd": round(sum(volumes), 1),
            "days": sorted({date.fromisoformat(k).isoweekday() for k in dosed}),
        }
        starts = [int(dose["st"]) for dose in doses]
        if len(doses) == 1:
            out["time"] = starts[0]
        elif len(doses) == DOSES_MAX and "hourly" in caps["types"]:
            out.update(type="hourly", min=starts[0] % 60)
        elif len(doses) <= caps["timer_max"]:
            out["type"] = "timer"
            out["intervals"] = [
                {"st": start, "volume": volume}
                for start, volume in zip(starts, volumes, strict=True)
            ]
        else:
            count = min(len(doses), DOSES_MAX)
            out["type"] = "custom"
            out["intervals"] = [{"st": starts[0], "end": starts[-1], "nd": count}]
        return out
