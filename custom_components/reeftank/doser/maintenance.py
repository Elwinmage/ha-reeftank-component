"""Maintenance tasks of the heads of the dosers reeftank drives.

Each head gets the tasks below, published with the maintenance contract of
the ReefTech integrations (ha-reefbeat-component, ha-aquamedic-component,
ha-reef-maintenance-component): a button stamping "done now" and carrying
everything as attributes (``reef_role``, ``task_key``, ``interval_days``,
``days_left``, ``overdue``, ``last_reset``, ``notify``), its interval
(number), its notification switch and its last date (date). ha-reef-card's
maintenance view and the "Reef maintenance watch" blueprint find them by
their ``reef_role``.

All the heads of a pump are on the pump's device: the head number is part of
the role (``maint_doser_head_2_calibration``) so the companions of each task
are found again.

The calibration is stamped on its own when the pump's integration reports a
newer calibration of the head (its ``last calibration`` sensor).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Final

from homeassistant.util import dt as dt_util

# Role prefix shared with the other ReefTech integrations (do not change)
ROLE_PREFIX: Final = "maint_"
# Days per display unit; storage is always in days
DAYS_PER_UNIT: Final[dict[str, int]] = {"days": 1, "weeks": 7, "months": 30}


@dataclass(frozen=True, slots=True)
class DoserTask:
    """A maintenance task of a head. ``key`` is stable forever (unique ids,
    storage, roles)."""

    key: str
    default_days: int
    min_days: int
    max_days: int
    unit: str
    icon: str
    # Stamped from the pump's "last calibration" sensor
    follows_calibration: bool = False

    def role(self, head: int) -> str:
        """``reef_role`` of the task's button on a head."""
        return f"{ROLE_PREFIX}doser_head_{head}_{self.key}"

    @property
    def translation_key(self) -> str:
        return f"{ROLE_PREFIX}doser_{self.key}"


TASKS: Final[tuple[DoserTask, ...]] = (
    # A peristaltic head drifts with its tube: calibrate monthly
    DoserTask("calibration", 28, 7, 182, "weeks", "mdi:scale-balance", True),
    # The tube of a peristaltic head wears out: replace twice a year
    DoserTask("tube", 180, 30, 720, "months", "mdi:pipe", False),
)


def days_left(last: datetime | None, interval_days: int) -> int | None:
    """Days before a task is due (negative: overdue), None never done."""
    if last is None:
        return None
    elapsed = (dt_util.now().date() - dt_util.as_local(last).date()).days
    return interval_days - elapsed


def task_attributes(
    task: DoserTask, head: int, last: datetime | None, interval: int, notify: bool
) -> dict[str, object]:
    """Attributes of a task's button (the maintenance contract)."""
    left = days_left(last, interval)
    return {
        "reef_role": task.role(head),
        "task_key": f"doser_head_{head}_{task.key}",
        "channel": head,
        "last_reset": last.isoformat() if last is not None else None,
        "interval_days": interval,
        "days_left": left,
        "overdue": left is not None and left < 0,
        "notify": notify,
    }
