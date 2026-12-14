"""What to make of a water test: the trend, and the dose each doser proposes.

A test recorded here is what the assisted dosing of the dosers works from.
This module gives whoever records one (a colorimeter, a card, an automation)
the whole picture in a single answer: how the result compares with the one
before, and what each doser regulated on that chemistry would do with it.
The dose can then be applied through the same door.

Reeftank knows no doser. An integration that regulates doses registers an
*advisor* in ``hass.data[DOSE_ADVISORS]`` under its own domain: a mapping
with two coroutine functions,

- ``advise(aquarium_id, parameter)`` gives a list of advice, one per head
  regulated on the chemistry in that aquarium::

      {"id": "...", "status": "proposal", "device": "ReefDose 4", "head": 2,
       "name": "Iodine", "unit": "mL/d", "current": 2.1, "proposed": 2.4,
       "limited": False}

  ``status`` is ``proposal`` (a new dose is proposed), ``confirmed`` (the
  current dose is right, nothing to change) or ``suspect`` (the result does
  not fit the history: test again; no dose is proposed). ``id`` names that
  very proposal, whatever the advisor needs to find it again;

- ``apply(advice_id)`` sends the proposed dose to the doser and gives
  ``{"applied": True, "status": "applied", "dose": 2.4}``; ``status`` is
  ``applied``, ``confirmed`` (dose kept), ``stale`` (the proposal is no
  longer the pending one), ``unknown`` or ``failed``.

Nothing is imported from these integrations and none is required: without
an advisor a test still gets its trend.
"""

from __future__ import annotations

import asyncio
import logging
import math
from collections.abc import Awaitable, Callable, Mapping
from typing import TYPE_CHECKING, Any, Final, cast

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import TEST_DECIMALS, TEST_UNITS

if TYPE_CHECKING:
    from . import ReefTankData

_LOGGER = logging.getLogger(__name__)

# hass.data key the dosing integrations register their advisor under. Shared
# by name: a doser writes it without importing anything from reeftank.
DOSE_ADVISORS: Final = "reeftech_dose_advisors"

# What a head makes of the last test
ADVICE_STATUSES: Final = ("proposal", "confirmed", "suspect")
# How applying an advice ended
APPLY_STATUSES: Final = ("applied", "confirmed", "stale", "unknown", "failed")

# An advisor only reads its own state; applying writes to the doser
ADVISE_TIMEOUT: Final = 10.0
APPLY_TIMEOUT: Final = 30.0

# The coroutine functions of an advisor (``advise``, ``apply``)
type _AdvisorFunction = Callable[..., Awaitable[Any]]


# =============================================================================
# Trend
# =============================================================================


def trend_of(
    history: list[tuple[float, float]], at: float | None, decimals: int
) -> dict[str, Any]:
    """A test against the one before it.

    ``history`` is the tests of a chemistry as (epoch, value); ``at`` names
    the test looked at (to the second), the latest when None. Gives its
    ``value`` and date, the ``previous`` one, the ``delta`` between them and
    the ``trend`` (``up``, ``down``, ``stable`` once rounded to the digits
    shown), and whether it is the ``latest`` test of the chemistry. Empty
    when the test is not in the history.
    """
    series = sorted(history)
    index = len(series) - 1
    if at is not None:
        index = next(
            (i for i, (stamp, _value) in enumerate(series) if int(stamp) == int(at)),
            -1,
        )
    if index < 0:
        return {}
    stamp, value = series[index]
    out: dict[str, Any] = {
        "value": value,
        "at": dt_util.utc_from_timestamp(stamp).isoformat(),
        "previous": None,
        "delta": None,
        "trend": None,
        "latest": index == len(series) - 1,
    }
    if index > 0:
        before_at, before = series[index - 1]
        delta = round(value - before, decimals + 2)
        shown = round(delta, decimals)
        out["previous"] = {
            "value": before,
            "at": dt_util.utc_from_timestamp(before_at).isoformat(),
        }
        out["delta"] = delta
        out["trend"] = "stable" if shown == 0 else ("up" if shown > 0 else "down")
    return out


# =============================================================================
# Advisors
# =============================================================================


def _advisors(hass: HomeAssistant) -> dict[str, Mapping[str, Any]]:
    """The advisors registered, by domain (bad entries left out)."""
    raw = hass.data.get(DOSE_ADVISORS)
    if not isinstance(raw, dict):
        return {}
    return {
        str(domain): cast(Mapping[str, Any], advisor)
        for domain, advisor in cast(dict[Any, Any], raw).items()
        if isinstance(advisor, Mapping)
    }


def _function(advisor: Mapping[str, Any], name: str) -> _AdvisorFunction | None:
    """A function of an advisor, None when it does not offer it."""
    function = advisor.get(name)
    return cast(_AdvisorFunction, function) if callable(function) else None


def _number(value: Any) -> float | None:
    """A finite number, None for anything else."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def _clean_advice(domain: str, raw: Any) -> dict[str, Any] | None:
    """An advice as given to the caller, None when it cannot be used.

    Its id is prefixed with the advisor's domain: that is how applying it
    finds its way back.
    """
    if not isinstance(raw, Mapping):
        return None
    item = cast(Mapping[str, Any], raw)
    ident, status = item.get("id"), item.get("status")
    if not isinstance(ident, str) or not ident or status not in ADVICE_STATUSES:
        return None
    current, proposed = _number(item.get("current")), _number(item.get("proposed"))
    # A dose to apply needs both ends; a suspect result proposes nothing
    if status != "suspect" and (current is None or proposed is None):
        return None
    head = item.get("head")
    return {
        "id": f"{domain}:{ident}",
        "source": domain,
        "status": status,
        "device": str(item.get("device") or domain),
        "head": head if isinstance(head, int) and not isinstance(head, bool) else None,
        "name": str(item["name"]) if item.get("name") else None,
        "unit": str(item.get("unit") or "mL/d"),
        "current": current,
        "proposed": None if status == "suspect" else proposed,
        "limited": bool(item.get("limited", False)),
    }


async def async_collect_advice(
    hass: HomeAssistant, aquarium_id: str, parameter: str
) -> list[dict[str, Any]]:
    """What every doser regulated on a chemistry of an aquarium advises.

    An advisor that fails or takes too long is left out and logged: a test
    is recorded and answered whatever the dosers do.
    """
    out: list[dict[str, Any]] = []
    for domain, advisor in _advisors(hass).items():
        advise = _function(advisor, "advise")
        if advise is None:
            continue
        try:
            async with asyncio.timeout(ADVISE_TIMEOUT):
                found = await advise(aquarium_id, parameter)
        except Exception:
            _LOGGER.exception("Dose advisor %s failed for %s", domain, parameter)
            continue
        if not isinstance(found, (list, tuple)):
            continue
        for raw in cast(list[Any], found):
            advice = _clean_advice(domain, raw)
            if advice is not None:
                out.append(advice)
    return out


async def async_apply_advice(hass: HomeAssistant, advice_id: str) -> dict[str, Any]:
    """Have the advisor an advice comes from apply it; how it ended.

    Never raises: ``applied`` False and a ``status`` tell what went wrong.
    """
    domain, _sep, ident = advice_id.partition(":")
    result: dict[str, Any] = {
        "advice": advice_id,
        "applied": False,
        "status": "unknown",
        "dose": None,
        "message": None,
    }
    apply = _function(_advisors(hass).get(domain, {}), "apply")
    if not ident or apply is None:
        return result
    try:
        async with asyncio.timeout(APPLY_TIMEOUT):
            raw = await apply(ident)
    except Exception as err:
        _LOGGER.exception("Dose advisor %s could not apply %s", domain, ident)
        return {**result, "status": "failed", "message": str(err) or type(err).__name__}
    if not isinstance(raw, Mapping):
        return {**result, "status": "failed"}
    answer = cast(Mapping[str, Any], raw)
    status = answer.get("status")
    applied = bool(answer.get("applied", False))
    if status not in APPLY_STATUSES:
        status = "applied" if applied else "failed"
    message = answer.get("message")
    return {
        **result,
        "applied": applied,
        "status": status,
        "dose": _number(answer.get("dose")),
        "message": str(message) if message else None,
    }


# =============================================================================
# The answer to a test
# =============================================================================


async def async_test_report(
    hass: HomeAssistant,
    data: ReefTankData,
    aquarium_id: str,
    parameter: str,
    at: float | None = None,
) -> dict[str, Any]:
    """A test of a chemistry, its trend and the doses advised from it.

    ``at`` names the test (the latest when None). The dosers work from the
    latest test only: an older one (a back-dated result) gets its trend and
    no advice.
    """
    doc = data.store.get(aquarium_id) or {}
    report: dict[str, Any] = {
        "aquarium": aquarium_id,
        "name": doc.get("name"),
        "parameter": parameter,
        "unit": TEST_UNITS[parameter],
        "value": None,
        "at": None,
        "previous": None,
        "delta": None,
        "trend": None,
        "latest": False,
        "advice": [],
    }
    report.update(
        trend_of(
            data.monitoring.tests_of(aquarium_id, parameter),
            at,
            TEST_DECIMALS[parameter],
        )
    )
    if report["latest"]:
        report["advice"] = await async_collect_advice(hass, aquarium_id, parameter)
    return report
