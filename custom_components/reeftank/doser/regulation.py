"""Assisted dosing of the heads of the third-party dosers (Chihiros).

You set a target for a parameter (KH, calcium…) and record your test results.
From the results and the volumes the pump reports dosed in between, reeftank
estimates what the tank consumes and proposes a daily dose for the head;
nothing reaches the pump until you apply it. The computation is the one of
the ReefDose and the Reefdoser EVO (regulation_core.py, shared with
ha-reefbeat-component and ha-aquamedic-component); what differs here:

- the pump's integration is not ours and is left unchanged: the current dose
  is read from its program and a dose applied through it (schedule.py);
- the test results are reeftank's own (the aquarium's chemistry history, the
  canonical home of a test): nothing to copy or keep in step. A result is
  flagged suspect when it does not fit what the history predicts, worked out
  again from the history each time, so correcting or deleting a test in
  reeftank is enough;
- the volume dosed each day is the pump's own counter (``dosed today``).

The pump belongs to the aquarium it is placed on (a device element of one of
its views), or to the only aquarium when there is one.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, fields
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, Final, cast

from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from ..catalog_tables import (
    LEGACY_TEST_IDS,
    MANUAL,
    PARAMETERS,
    WATER_TESTS,
    decimals,
    test_value,
)
from ..const import TEST_UNITS
from ..models import placed_devices
from . import chihiros, schedule
from .chihiros import ChihirosPump
from .observed import Observed
from .regulation_core import (
    Measurement,
    Proposal,
    apply_verdict,
    as_dict,
    as_list,
    confirmation,
    dose_advice,
    dose_moved,
    dosed_between,
    effect_per_ml,
    estimate_consumption,
    is_suspect,
    parse_dt,
    proposal_worth_it,
    propose_dose,
    split_advice_id,
    unit_factor,
    usual_interval,
)
from .supplements import supplement_target
from .visibility import async_show_regulation

if TYPE_CHECKING:
    from .. import ReefTankData

_LOGGER = logging.getLogger(__name__)

MODES: Final[list[str]] = ["off", "assisted"]
STATUSES: Final[list[str]] = [
    "off",
    "not_configured",
    "waiting_data",
    "in_range",
    "proposal",
    "dose_confirmed",
    "retest_suggested",
]

# Days of dosed volumes kept, dose changes kept per head
HISTORY_DAYS: Final[int] = 180
CHANGES_KEPT: Final[int] = 50
# Largest daily dose proposed (mL), and the step the pump doses to
MAX_DAILY_DOSE_ML: Final[float] = 999.9
DOSE_STEP: Final[float] = 0.1
# Source of a test result in the measurements attribute
SOURCE: Final[str] = "reeftank"

SETTING_BOUNDS: Final[dict[str, tuple[float, float]]] = {
    "target": (0.0, 2000.0),
    "potency": (0.0, 1000.0),
    "tolerance": (0.0, 500.0),
    "tank_volume": (0.0, 20000.0),
    "max_change_pct": (5.0, 100.0),
    "correction_days": (1.0, 14.0),
    "measurement": (0.0, 2000.0),
    "reagent_ml": (0.0, 100.0),
}

# Settings changing the proposal
_PROPOSAL_SETTINGS: Final[frozenset[str]] = frozenset(
    {
        "mode",
        "parameter",
        "target",
        "potency",
        "tolerance",
        "tank_volume",
        "max_change_pct",
        "correction_days",
    }
)


def assisted_parameters() -> list[str]:
    """Parameters a head can regulate: in the catalog and tested in reeftank
    (the salinity is the brine's, not offered)."""
    return [p for p in PARAMETERS if p != "salinity" and p in TEST_UNITS]


def head_key(device_id: str, head: int) -> str:
    """Key of a head in the store."""
    return f"{device_id}:{head}"


def reeftank_factor(parameter: str) -> float:
    """What a reeftank test result is multiplied by to be in the unit the
    regulation counts the parameter in (reeftank: ppb, regulation: ppm)."""
    return unit_factor(TEST_UNITS.get(parameter), PARAMETERS[parameter].unit)


# =============================================================================
# Settings and state
# =============================================================================


@dataclass(slots=True)
class HeadSettings:
    """Regulation settings of one head (those of the ReefDose).

    ``potency``: how much one mL raises the parameter in 100 L of water.
    ``tank_volume`` 0: the volume of the pump's aquarium.
    ``measurement``: the value typed in before pressing "record";
    ``test_kit``/``reagent_ml``: a catalog water test and the reagent used,
    which then give it. ``last_tests``: the test last chosen per parameter.
    """

    mode: str = "off"
    parameter: str = "kh"
    target: float = 8.0
    potency: float = 0.0
    tolerance: float = 0.2
    tank_volume: float = 0.0
    max_change_pct: float = 20.0
    correction_days: float = 3.0
    measurement: float = 0.0
    test_kit: str = MANUAL
    reagent_ml: float = 0.0
    last_tests: dict[str, str] = field(default_factory=dict[str, str])

    @classmethod
    def default(cls) -> HeadSettings:
        """Settings of a new head: KH, with the catalog's target."""
        settings = cls()
        if "kh" in PARAMETERS:
            settings.target = PARAMETERS["kh"].target
            settings.tolerance = PARAMETERS["kh"].tolerance
        return settings

    @classmethod
    def from_dict(cls, raw: Any) -> HeadSettings:
        """Settings read back from the store; unknown or bad values dropped."""
        settings = cls.default()
        data = as_dict(raw) or {}
        for f in fields(cls):
            if f.name not in data:
                continue
            try:
                settings.set(f.name, data[f.name], reset_parameter=False)
            except ValueError:
                _LOGGER.debug("Dropping stored setting %s=%r", f.name, data[f.name])
        return settings

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    def set(self, key: str, value: Any, reset_parameter: bool = True) -> None:
        """Change one setting, checked.

        Another parameter brings its target and tolerance, unless
        ``reset_parameter`` is False (reading the store back).

        @raise ValueError: unknown key or invalid value
        """
        if key == "mode":
            if value not in MODES:
                raise ValueError(f"unknown mode {value!r}")
            self.mode = value
        elif key == "parameter":
            if value not in assisted_parameters():
                raise ValueError(f"unknown parameter {value!r}")
            if reset_parameter and value != self.parameter:
                self._use_parameter(value)
            self.parameter = value
        elif key == "last_tests":
            self._set_last_tests(value)
        elif key == "test_kit":
            self._set_test_kit(value)
        else:
            self._set_number(key, value)

    def _set_last_tests(self, value: Any) -> None:
        if not isinstance(value, dict):
            raise ValueError("last_tests must map parameters to test ids")
        last: dict[str, str] = {}
        for parameter, test in cast(dict[Any, Any], value).items():
            if not isinstance(parameter, str) or not isinstance(test, str):
                raise ValueError("last_tests must map parameters to test ids")
            last[parameter] = LEGACY_TEST_IDS.get(test, test)
        self.last_tests = last

    def _set_test_kit(self, value: Any) -> None:
        value = LEGACY_TEST_IDS.get(value, value)
        if value != MANUAL and (
            value not in WATER_TESTS or WATER_TESTS[value].parameter != self.parameter
        ):
            raise ValueError(f"water test {value!r} does not test {self.parameter}")
        if value != self.test_kit:
            self.reagent_ml = 0.0
        self.test_kit = value
        self.last_tests[self.parameter] = value

    def _set_number(self, key: str, value: Any) -> None:
        if key not in SETTING_BOUNDS:
            raise ValueError(f"unknown setting {key!r}")
        try:
            number = float(value)
        except (TypeError, ValueError) as err:
            raise ValueError(f"{key} must be a number") from err
        low, high = SETTING_BOUNDS[key]
        if not math.isfinite(number) or not low <= number <= high:
            raise ValueError(f"{key} must be within [{low}, {high}]")
        if key == "reagent_ml" and self.test_kit != MANUAL:
            # Checked against the table of the test before it is kept
            WATER_TESTS[self.test_kit].value(number)
        setattr(self, key, number)

    def _use_parameter(self, parameter: str) -> None:
        param = PARAMETERS[parameter]
        self.target = param.target
        self.tolerance = param.tolerance
        remembered = self.last_tests.get(parameter, MANUAL)
        if remembered != MANUAL and (
            remembered not in WATER_TESTS
            or WATER_TESTS[remembered].parameter != parameter
        ):
            remembered = MANUAL
        if remembered != self.test_kit:
            self.test_kit = remembered
            self.reagent_ml = 0.0

    def kit_measurement(self) -> float | None:
        """Result worked out from the reagent used, None if typed in.

        @raise ValueError: an amount the table of the test does not cover
        """
        value = test_value(self.test_kit, self.reagent_ml)
        if value is None:
            return None
        low, high = SETTING_BOUNDS["measurement"]
        return min(
            max(round(value, decimals(PARAMETERS[self.parameter].step)), low), high
        )


@dataclass
class HeadState:
    """Regulation state of one head."""

    settings: HeadSettings = field(default_factory=HeadSettings.default)
    # Volume the pump reported dosed per day (ISO date -> mL)
    daily: dict[str, float] = field(default_factory=dict[str, float])
    # Doses of a program Home Assistant did not send (observed.py)
    observed: Observed = field(default_factory=Observed)
    proposal: Proposal | None = None
    # Dose changes: {"at", "from", "to", "action"}
    history: list[dict[str, Any]] = field(default_factory=list[dict[str, Any]])
    # Date (epoch) of the test the last proposal was applied or dismissed
    # for: no new proposal until a newer test
    handled_test: float | None = None
    status: str = "off"
    details: dict[str, Any] = field(default_factory=dict[str, Any])

    @classmethod
    def from_dict(cls, raw: Any) -> HeadState:
        data = as_dict(raw) or {}
        daily = as_dict(data.get("daily")) or {}
        handled = data.get("handled_test")
        return cls(
            settings=HeadSettings.from_dict(data.get("settings")),
            daily={
                k: float(v) for k, v in daily.items() if isinstance(v, (int, float))
            },
            observed=Observed.from_dict(data.get("observed")),
            proposal=Proposal.from_dict(data.get("proposal")),
            history=[
                h for h in (as_dict(i) for i in as_list(data.get("history"))) if h
            ],
            handled_test=float(handled) if isinstance(handled, (int, float)) else None,
            details=as_dict(data.get("details")) or {},
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "settings": self.settings.as_dict(),
            "daily": dict(self.daily),
            "observed": self.observed.as_dict(),
            "proposal": self.proposal.as_dict() if self.proposal else None,
            "history": list(self.history),
            "handled_test": self.handled_test,
            "details": dict(self.details),
        }

    def prune(self, now: datetime) -> None:
        """Drop what is older than the history kept."""
        limit = (now - timedelta(days=HISTORY_DAYS)).date().isoformat()
        self.daily = {k: v for k, v in self.daily.items() if k >= limit}
        self.history = self.history[-CHANGES_KEPT:]


def flag_suspects(
    tests: list[tuple[datetime, float]],
    parameter: str,
    dosed: Callable[[datetime, datetime], float],
    effect: float | None,
    tolerance: float,
) -> list[Measurement]:
    """The test results of a parameter, each checked against what the ones
    before predict (oldest first).

    A result far from the prediction is suspect; the next one, when within
    the tolerance of it, confirms the jump (both then count).
    """
    series: list[Measurement] = []
    for at, value in sorted(tests):
        measurement = Measurement(
            at=at, parameter=parameter, value=value, source=SOURCE
        )
        if series and effect:
            previous = series[-1]
            if previous.suspect and abs(previous.value - value) <= tolerance:
                previous.suspect = False
            else:
                measurement.suspect = is_suspect(
                    previous,
                    value,
                    at,
                    estimate_consumption(series, dosed, effect),
                    dosed(previous.at, at),
                    effect,
                    tolerance,
                )
        series.append(measurement)
    return series


# =============================================================================
# Regulator
# =============================================================================


class DoseRegulator:
    """Assisted dosing of every head of the Chihiros pumps reeftank drives.

    ``store`` holds the head states (see DoserStore); ``pumps`` is kept by the
    doser manager. Changes are announced with ``store.notify()``.
    """

    def __init__(self, hass: HomeAssistant, data: ReefTankData, store: Any) -> None:
        self.hass = hass
        self.data = data
        self.store = store
        self.pumps: dict[str, ChihirosPump] = {}
        # Heads whose counter is being followed (see Observed.record)
        self._followed: set[tuple[str, int]] = set()

    def now(self) -> datetime:
        return dt_util.now()

    # ---- pump ------------------------------------------------------------

    def heads(self) -> list[tuple[str, int]]:
        """Every head of the pumps, its state created."""
        out: list[tuple[str, int]] = []
        for device_id, pump in self.pumps.items():
            for head in sorted(pump.heads):
                self.store.head(device_id, head)
                out.append((device_id, head))
        return out

    def head_state(self, device_id: str, head: int) -> HeadState:
        return cast(HeadState, self.store.head(device_id, head))

    def external(self, device_id: str, head: int) -> bool:
        """Whether a head runs a program Home Assistant did not send."""
        pump = self.pumps.get(device_id)
        if pump is None or schedule.read(self.hass, pump, head)["type"] is not None:
            return False
        mode = chihiros.read_state(
            self.hass, pump.entity(head, chihiros.TK_SCHEDULE_MODE)
        )
        if mode is not None and mode.state == "inactive":
            return False
        if mode is not None and mode.state in schedule.THEMICDIET_TYPES:
            return True
        observed = self.head_state(device_id, head).observed
        return observed.seen(dt_util.as_local(self.now()).date())

    def observed_program(self, device_id: str, head: int) -> dict[str, Any] | None:
        """What such a program looks like, None before a whole day was seen."""
        pump = self.pumps.get(device_id)
        if pump is None or not self.external(device_id, head):
            return None
        return self.head_state(device_id, head).observed.program(
            dt_util.as_local(self.now()).date(), schedule.capabilities(pump, head)
        )

    def daily_dose(self, device_id: str, head: int) -> float | None:
        """Daily dose of the program of a head (mL), running or not: the one
        sent, else the one observed; None when it is not known (yet)."""
        pump = self.pumps.get(device_id)
        if pump is None:
            return None
        sent = schedule.read(self.hass, pump, head)
        if sent["type"] is not None:
            return float(sent["dd"])
        if not self.external(device_id, head):
            return 0.0
        observed = self.observed_program(device_id, head)
        return None if observed is None else float(observed["dd"])

    def current_dose(self, device_id: str, head: int) -> float:
        pump = self.pumps.get(device_id)
        if pump is None:
            return 0.0
        observed = self.observed_program(device_id, head)
        if observed is not None:
            return float(observed["dd"])
        return schedule.current_dose(self.hass, pump, head)

    @callback
    def observe(self, device_id: str, head: int) -> None:
        """A counter of a head changed: write down the doses of a program
        Home Assistant did not send."""
        pump = self.pumps[device_id]
        counter = chihiros.program_dosed_today(self.hass, pump, head)
        key = (device_id, head)
        if counter is None:
            self._followed.discard(key)
            return
        gap = key not in self._followed
        self._followed.add(key)
        state = self.head_state(device_id, head)
        if schedule.read(self.hass, pump, head)["type"] is not None:
            if state.observed.days:
                state.observed = Observed()
                self.store.async_delay_save()
            return
        if state.observed.record(dt_util.as_local(self.now()), counter, gap):
            self.store.async_delay_save()
            self.store.notify()

    @callback
    def log_dosed(
        self, device_id: str, head: int, when: datetime, volume: float
    ) -> None:
        """The pump's "dosed today" counter: the day's volume is its highest
        value (it starts over at midnight)."""
        if volume < 0:
            return
        state = self.head_state(device_id, head)
        day = dt_util.as_local(when).date().isoformat()
        if volume > state.daily.get(day, -1.0):
            state.daily[day] = round(volume, 3)
            self.store.async_delay_save()

    def aquarium_of(self, device_id: str) -> str | None:
        """The aquarium a pump is placed on, else the only one."""
        docs = self.data.store.all()
        for doc in docs:
            if device_id in placed_devices(doc):
                return cast(str, doc["id"])
        return cast(str, docs[0]["id"]) if len(docs) == 1 else None

    def volume(self, device_id: str, head: int) -> tuple[float | None, str | None]:
        """Water volume (L) and where it comes from: the user's, else the
        aquarium's."""
        settings = self.head_state(device_id, head).settings
        if settings.tank_volume > 0:
            return settings.tank_volume, "user"
        aquarium = self.aquarium_of(device_id)
        doc = self.data.store.get(aquarium) if aquarium else None
        value = (doc or {}).get("water_volume_l")
        if isinstance(value, (int, float)) and value > 0:
            return round(float(value), 1), SOURCE
        return None, None

    # ---- tests -----------------------------------------------------------

    def _dosed_fn(
        self, device_id: str, head: int
    ) -> Callable[[datetime, datetime], float]:
        state = self.head_state(device_id, head)
        fallback = self.current_dose(device_id, head)
        now = self.now()

        def dosed(start: datetime, end: datetime) -> float:
            return dosed_between(start, end, state.daily, fallback, now)

        return dosed

    def _effect(self, device_id: str, head: int) -> float | None:
        settings = self.head_state(device_id, head).settings
        volume, _ = self.volume(device_id, head)
        if not volume or settings.potency <= 0:
            return None
        return effect_per_ml(settings.potency, volume)

    def series(self, device_id: str, head: int) -> list[Measurement]:
        """Test results of the head's parameter in its aquarium (regulation
        unit), suspects flagged, oldest first."""
        settings = self.head_state(device_id, head).settings
        aquarium = self.aquarium_of(device_id)
        if aquarium is None:
            return []
        parameter = settings.parameter
        factor = reeftank_factor(parameter)
        tests = [
            (dt_util.utc_from_timestamp(at), round(value * factor, 9))
            for at, value in self.data.monitoring.tests_of(aquarium, parameter)
        ]
        return flag_suspects(
            tests,
            parameter,
            self._dosed_fn(device_id, head),
            self._effect(device_id, head),
            settings.tolerance,
        )

    def measured_value(
        self, device_id: str, head: int
    ) -> tuple[float | None, str | None]:
        """Latest result of the head's parameter and where it comes from."""
        series = self.series(device_id, head)
        return (series[-1].value, SOURCE) if series else (None, None)

    async def async_record(self, device_id: str, head: int) -> dict[str, Any]:
        """Record the result prepared on the head in its aquarium.

        The result is worked out from the reagent used with the head's water
        test, else the value typed in. Reeftank then announces the new test
        and the regulation reacts to it like to any other.

        @raise ValueError: the pump is on no aquarium, or a reagent amount
        the test's table does not cover
        """
        aquarium = self.aquarium_of(device_id)
        if aquarium is None:
            raise ValueError("the pump is not placed on an aquarium")
        settings = self.head_state(device_id, head).settings
        kit = settings.kit_measurement()
        value = settings.measurement if kit is None else kit
        factor = reeftank_factor(settings.parameter)
        self.data.monitoring.async_record_test(
            aquarium,
            settings.parameter,
            round(value / factor, 9),
            dt_util.utcnow(),
        )
        return {"recorded": True, "aquarium": aquarium, "value": value}

    # ---- settings --------------------------------------------------------

    async def async_set(self, device_id: str, head: int, key: str, value: Any) -> None:
        """Change a setting of a head, then recompute its state."""
        state = self.head_state(device_id, head)
        was_off = state.settings.mode == "off"
        state.settings.set(key, value)
        if key == "mode" and was_off != (value == "off"):
            async_show_regulation(self.hass, device_id, head, value != "off")
        if key in _PROPOSAL_SETTINGS:
            # Other settings: the last test is worth a new look
            state.handled_test = None
            self._propose(device_id, head)
        self.refresh_status(device_id, head)
        await self._async_changed()

    async def async_supplement_changed(self, device_id: str, head: int) -> None:
        """Another supplement on a head: set the regulation to what it raises.

        A head in assisted dosing keeps the settings of the user, but for a
        potency never set. The one of the supplement before is not kept: a
        dose worked out from it would be wrong.
        """
        state = self.head_state(device_id, head)
        settings = state.settings
        target = supplement_target(self.hass, self.store.supplement(device_id, head))
        if settings.mode == "off":
            settings.potency = 0.0
            if target is not None:
                self._use_target(settings, target)
        elif (
            target is None
            or target[1] is None
            or settings.potency > 0
            or settings.parameter != target[0]
        ):
            return
        else:
            settings.potency = target[1]
            self._propose(device_id, head)
        self.refresh_status(device_id, head)
        await self._async_changed()

    @staticmethod
    def _use_target(settings: HeadSettings, target: tuple[str, float | None]) -> None:
        parameter, potency = target
        if parameter in assisted_parameters():
            settings.set("parameter", parameter)
            settings.potency = potency or 0.0

    @callback
    def async_set_unused_heads(self) -> None:
        """Heads whose supplement was chosen before the regulation followed
        it: only those whose settings were never touched."""
        for device_id, head in self.heads():
            settings = self.head_state(device_id, head).settings
            target = supplement_target(
                self.hass, self.store.supplement(device_id, head)
            )
            if target is not None and settings == HeadSettings.default():
                self._use_target(settings, target)
                self.store.async_delay_save()

    # ---- proposal --------------------------------------------------------

    def _propose(self, device_id: str, head: int) -> None:
        """Propose a daily dose from the last valid result."""
        state = self.head_state(device_id, head)
        settings = state.settings
        effect = self._effect(device_id, head)
        if settings.mode != "assisted" or effect is None:
            state.proposal = None
            return
        tested = self.series(device_id, head)
        valid = [m for m in tested if not m.suspect]
        # The last test is in doubt (retest), or its proposal already handled
        if (
            not valid
            or tested[-1].suspect
            or state.handled_test == tested[-1].at.timestamp()
        ):
            state.proposal = None
            return
        proposal = propose_dose(
            target=settings.target,
            tolerance=settings.tolerance,
            correction_days=settings.correction_days,
            max_change_pct=settings.max_change_pct,
            max_rate=PARAMETERS[settings.parameter].max_rate,
            measured=valid[-1].value,
            current_dose=self.current_dose(device_id, head),
            consumption=estimate_consumption(
                valid, self._dosed_fn(device_id, head), effect
            ),
            effect=effect,
            at=self.now(),
            max_dose=MAX_DAILY_DOSE_ML,
            step=DOSE_STEP,
            test_days=usual_interval(valid),
        )
        state.proposal = (
            proposal if proposal_worth_it(proposal) else confirmation(proposal)
        )
        state.details = {"last_proposal": proposal.as_dict()}

    @callback
    def async_tests_changed(self, aquarium_id: str) -> None:
        """A test of an aquarium was recorded, corrected or deleted (or its
        analysis ran): its heads show the new history, and those in assisted
        mode work their proposal out again."""
        concerned = changed = False
        for device_id, head in self.heads():
            if self.aquarium_of(device_id) != aquarium_id:
                continue
            concerned = True
            state = self.head_state(device_id, head)
            if state.settings.mode != "assisted":
                continue
            before = _outcome(state)
            self._propose(device_id, head)
            self.refresh_status(device_id, head)
            changed = changed or before != _outcome(state)
        if changed:
            self.store.async_delay_save()
        if concerned:
            self.store.notify()

    @callback
    def async_review(self) -> None:
        """Every head looks at its aquarium again (placed, volume changed)."""
        for device_id, head in self.heads():
            if self.head_state(device_id, head).settings.mode == "assisted":
                self._propose(device_id, head)
            self.refresh_status(device_id, head)

    def _handle(self, device_id: str, head: int, action: str) -> Proposal | None:
        """Close the pending proposal of a head with ``action``."""
        state = self.head_state(device_id, head)
        proposal = state.proposal
        if proposal is None:
            return None
        state.history.append(
            {
                "at": self.now().isoformat(),
                "from": proposal.current,
                "to": proposal.dose,
                "action": action,
            }
        )
        series = self.series(device_id, head)
        state.handled_test = series[-1].at.timestamp() if series else None
        state.proposal = None
        state.prune(self.now())
        self.refresh_status(device_id, head)
        return proposal

    async def async_apply(self, device_id: str, head: int) -> float | None:
        """Send the pending proposal to the pump."""
        proposal = self.head_state(device_id, head).proposal
        if proposal is None:
            return None
        if not proposal.confirmed:
            await schedule.async_apply_dose(
                self.hass, self.pumps[device_id], head, proposal.dose
            )
        self._handle(device_id, head, "confirmed" if proposal.confirmed else "applied")
        await self._async_changed()
        return proposal.dose

    async def async_dismiss(self, device_id: str, head: int) -> None:
        """Forget the pending proposal."""
        self._handle(device_id, head, "dismissed")
        await self._async_changed()

    async def _async_changed(self) -> None:
        await self.store.async_save()
        self.store.notify()

    # ---- dose advice for reeftank ---------------------------------------

    def _repropose_if_moved(self, device_id: str, head: int) -> bool:
        """Work the pending proposal of a head out again when the dose set on
        the pump is no longer the one it started from; whether it was."""
        state = self.head_state(device_id, head)
        if not dose_moved(state.proposal, self.current_dose(device_id, head)):
            return False
        self._propose(device_id, head)
        self.refresh_status(device_id, head)
        return True

    async def async_advise(
        self, aquarium_id: str, parameter: str
    ) -> list[dict[str, Any]]:
        """What the heads regulated on a chemistry make of its last test in
        an aquarium (ids: ``<device_id>:<head>:<token>``)."""
        advices: list[dict[str, Any]] = []
        changed = False
        for device_id, head in self.heads():
            state = self.head_state(device_id, head)
            if (
                state.settings.mode != "assisted"
                or state.settings.parameter != parameter
                or self.aquarium_of(device_id) != aquarium_id
            ):
                continue
            changed = self._repropose_if_moved(device_id, head) or changed
            pump = self.pumps[device_id]
            advice = dose_advice(
                head_key(device_id, head),
                state.status,
                state.proposal,
                self.current_dose(device_id, head),
                pump.name,
                head,
                chihiros.liquid(self.hass, pump, head),
            )
            if advice is not None:
                advices.append(advice)
        if changed:
            await self._async_changed()
        return advices

    async def async_apply_advice(self, advice_id: str) -> dict[str, Any]:
        """Send the dose an advice proposed, if it is still the pending
        proposal of its head (``stale`` otherwise: nothing sent)."""
        ident, token = split_advice_id(advice_id)
        device_id, _sep, number = ident.rpartition(":")
        head = int(number) if number.isdigit() else 0
        if (device_id, head) not in self.heads():
            return {"applied": False, "status": "unknown"}
        state = self.head_state(device_id, head)
        proposal = state.proposal
        refused = apply_verdict(
            state.status, proposal, token, self.current_dose(device_id, head)
        )
        if refused is not None or proposal is None:
            if self._repropose_if_moved(device_id, head):
                await self._async_changed()
            return {"applied": False, "status": refused or "stale"}
        dose = await self.async_apply(device_id, head)
        if proposal.confirmed:
            return {"applied": False, "status": "confirmed", "dose": dose}
        return {"applied": True, "status": "applied", "dose": dose}

    # ---- status ----------------------------------------------------------

    def missing(self, device_id: str, head: int) -> list[str]:
        settings = self.head_state(device_id, head).settings
        missing: list[str] = []
        if self.aquarium_of(device_id) is None:
            missing.append("aquarium")
        if self.volume(device_id, head)[0] is None:
            missing.append("tank_volume")
        if settings.potency <= 0:
            missing.append("potency")
        return missing

    def refresh_status(self, device_id: str, head: int) -> None:
        """Compute the status and the details of a head."""
        state = self.head_state(device_id, head)
        last = {k: v for k, v in state.details.items() if k == "last_proposal"}
        if state.settings.mode != "assisted":
            state.status, state.details = "off", {}
            return
        missing = self.missing(device_id, head)
        series = self.series(device_id, head) if not missing else []
        if missing:
            state.status, state.details = "not_configured", {"missing": missing}
        elif not series:
            state.status, state.details = "waiting_data", last
        elif series[-1].suspect:
            state.status, state.details = "retest_suggested", last
        elif state.proposal is not None:
            state.status = "dose_confirmed" if state.proposal.confirmed else "proposal"
            state.details = last
        else:
            state.status, state.details = "in_range", last


def _outcome(state: HeadState) -> tuple[Any, ...]:
    """What a head shows of its regulation (its proposal without its date)."""
    proposal = state.proposal
    shown = (
        None
        if proposal is None
        else (proposal.current, proposal.dose, proposal.confirmed)
    )
    return (shown, state.status)


def parse_when(value: Any) -> datetime | None:
    """A timestamp state (ISO-8601), aware; None when it is not one."""
    return parse_dt(value)
