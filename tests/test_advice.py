"""What a water test answers: its trend and the doses advised from it."""

from __future__ import annotations

import asyncio
from typing import Any, cast

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.reeftank import advice as advice_module
from custom_components.reeftank.advice import (
    DOSE_ADVISORS,
    async_apply_advice,
    async_collect_advice,
    trend_of,
)
from custom_components.reeftank.const import DOMAIN

DAY = 86400.0


# =============================================================================
# Trend (pure)
# =============================================================================


def test_trend_empty_history() -> None:
    """No test, nothing to say."""
    assert trend_of([], None, 2) == {}


def test_trend_first_test_has_no_previous() -> None:
    """The first result of a chemistry has nothing to be compared with."""
    out = trend_of([(1000.0, 8.2)], None, 2)
    assert out["value"] == 8.2
    assert out["previous"] is None
    assert out["delta"] is None
    assert out["trend"] is None
    assert out["latest"] is True


@pytest.mark.parametrize(
    ("before", "after", "decimals", "delta", "trend"),
    [
        (0.06, 0.05, 2, -0.01, "down"),
        (8.0, 8.3, 2, 0.3, "up"),
        (430.0, 430.3, 0, 0.3, "stable"),  # nothing left once rounded as shown
        (0.02, 0.02, 3, 0.0, "stable"),
    ],
)
def test_trend_direction(
    before: float, after: float, decimals: int, delta: float, trend: str
) -> None:
    """Up, down, or stable at the digits the chemistry is shown with."""
    out = trend_of([(1000.0, before), (1000.0 + 7 * DAY, after)], None, decimals)
    assert out["delta"] == pytest.approx(delta)
    assert out["trend"] == trend
    assert out["previous"]["value"] == before
    assert out["previous"]["at"].startswith("1970-01-01T00:16:40")


def test_trend_of_an_older_test() -> None:
    """A test named by its date is compared with the one before it."""
    history = [(1000.0, 8.0), (2000.0, 8.4), (3000.0, 8.1)]
    out = trend_of(history, 2000.9, 2)  # to the second
    assert out["value"] == 8.4
    assert out["previous"]["value"] == 8.0
    assert out["trend"] == "up"
    assert out["latest"] is False
    assert trend_of(history, 2500.0, 2) == {}


def test_trend_sorts_its_history() -> None:
    """The order the tests are given in does not matter."""
    out = trend_of([(3000.0, 8.1), (1000.0, 8.0)], None, 2)
    assert out["value"] == 8.1
    assert out["previous"]["value"] == 8.0


# =============================================================================
# The water_test answer
# =============================================================================


async def _test(
    hass: HomeAssistant, parameter: str, value: float, at: str | None = None
) -> dict[str, Any]:
    data: dict[str, Any] = {"aquarium": "a1b2", "parameter": parameter, "value": value}
    if at is not None:
        data["at"] = at
    response = await hass.services.async_call(
        DOMAIN, "water_test", data, blocking=True, return_response=True
    )
    await hass.async_block_till_done()
    assert isinstance(response, dict)
    return response


async def test_water_test_answers_with_the_trend(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """A test recorded with a response says how it compares with the last."""
    first = await _test(hass, "i", 60, "2026-12-01T10:00:00+00:00")
    assert first["aquarium"] == "a1b2"
    assert first["name"] == "Reefer 425"
    assert first["parameter"] == "i"
    assert first["unit"] == "ppb"
    assert first["value"] == 60.0
    assert first["previous"] is None
    assert first["trend"] is None
    assert first["latest"] is True
    assert first["advice"] == []

    second = await _test(hass, "i", 50, "2026-12-08T10:00:00+00:00")
    assert second["value"] == 50.0
    assert second["at"] == "2026-12-08T10:00:00+00:00"
    assert second["previous"] == {"value": 60.0, "at": "2026-12-01T10:00:00+00:00"}
    assert second["delta"] == -10.0
    assert second["trend"] == "down"


async def test_water_test_without_response_answers_nothing(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """Called as before, the action records and returns nothing."""
    called: list[str] = []

    async def advise(aquarium_id: str, parameter: str) -> list[dict[str, Any]]:
        called.append(parameter)
        return []

    hass.data[DOSE_ADVISORS] = {"doser": {"advise": advise}}
    response = await hass.services.async_call(
        DOMAIN,
        "water_test",
        {"aquarium": "a1b2", "parameter": "ca", "value": 430},
        blocking=True,
    )
    assert response is None
    assert entry.runtime_data.monitoring.last_test("a1b2", "ca")[1] == 430.0
    assert called == []


def _advisor(
    advice: list[Any], applied: dict[str, Any] | None = None
) -> tuple[dict[str, Any], list[Any]]:
    """An advisor giving ``advice``, and the log of what it was asked."""
    calls: list[Any] = []

    async def advise(aquarium_id: str, parameter: str) -> list[Any]:
        calls.append(("advise", aquarium_id, parameter))
        return advice

    async def apply(advice_id: str) -> dict[str, Any]:
        calls.append(("apply", advice_id))
        return applied or {"applied": True, "status": "applied", "dose": 2.4}

    return {"advise": advise, "apply": apply}, calls


PROPOSAL = {
    "id": "entry1:2:1765188000",
    "status": "proposal",
    "device": "ReefDose 4",
    "head": 2,
    "name": "Iodine",
    "unit": "mL/d",
    "current": 2.1,
    "proposed": 2.4,
    "limited": False,
}


async def test_water_test_answers_with_the_dose_advice(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """Each doser regulated on the chemistry says what it would dose."""
    advisor, calls = _advisor([PROPOSAL])
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}

    report = await _test(hass, "i", 50)
    assert calls == [("advise", "a1b2", "i")]
    assert report["advice"] == [
        {
            "id": "redsea:entry1:2:1765188000",
            "source": "redsea",
            "status": "proposal",
            "device": "ReefDose 4",
            "head": 2,
            "name": "Iodine",
            "unit": "mL/d",
            "current": 2.1,
            "proposed": 2.4,
            "limited": False,
        }
    ]


async def test_advice_of_several_dosers(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """Every registered integration is asked; each advice says where from."""
    redsea, _ = _advisor([PROPOSAL])
    aquamedic, _ = _advisor(
        [
            {
                "id": "abc:1:5",
                "status": "confirmed",
                "device": "Reefdoser EVO 4",
                "head": 1,
                "current": 3.0,
                "proposed": 3.0,
            }
        ]
    )
    hass.data[DOSE_ADVISORS] = {"redsea": redsea, "aquamedic": aquamedic}
    found = await async_collect_advice(hass, "a1b2", "i")
    assert [a["source"] for a in found] == ["redsea", "aquamedic"]
    assert found[1]["id"] == "aquamedic:abc:1:5"
    assert found[1]["status"] == "confirmed"
    assert found[1]["name"] is None
    assert found[1]["unit"] == "mL/d"


async def test_suspect_advice_proposes_no_dose(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """A result that does not fit the history: test again, no dose."""
    advisor, _ = _advisor(
        [
            {
                "id": "e:1:9",
                "status": "suspect",
                "device": "ReefDose 4",
                "head": 1,
                "current": 2.1,
                "proposed": 9.9,  # whatever the advisor says, never shown
            }
        ]
    )
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    (found,) = await async_collect_advice(hass, "a1b2", "i")
    assert found["status"] == "suspect"
    assert found["current"] == 2.1
    assert found["proposed"] is None


@pytest.mark.parametrize(
    "bad",
    [
        "not a mapping",
        {"status": "proposal", "current": 1.0, "proposed": 2.0},  # no id
        {"id": "", "status": "proposal", "current": 1.0, "proposed": 2.0},
        {"id": "x", "status": "whatever", "current": 1.0, "proposed": 2.0},
        {"id": "x", "status": "proposal", "current": 1.0},  # no dose
        {"id": "x", "status": "proposal", "current": "1", "proposed": 2.0},
        {"id": "x", "status": "proposal", "current": 1.0, "proposed": float("nan")},
        {"id": "x", "status": "confirmed", "current": True, "proposed": 2.0},
    ],
)
async def test_unusable_advice_is_left_out(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry, bad: Any
) -> None:
    """An advice that cannot be shown or applied is dropped, the rest kept."""
    advisor, _ = _advisor([bad, PROPOSAL])
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    found = await async_collect_advice(hass, "a1b2", "i")
    assert [a["id"] for a in found] == ["redsea:entry1:2:1765188000"]


async def test_failing_advisor_does_not_break_the_test(
    hass: HomeAssistant,
    saved: dict[str, Any],
    entry: MockConfigEntry,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A doser that fails, hangs or answers nonsense is skipped."""

    async def raising(aquarium_id: str, parameter: str) -> list[Any]:
        raise RuntimeError("boom")

    async def hanging(aquarium_id: str, parameter: str) -> list[Any]:
        await asyncio.sleep(3600)
        return []

    async def nonsense(aquarium_id: str, parameter: str) -> Any:
        return {"not": "a list"}

    good, _ = _advisor([PROPOSAL])
    monkeypatch.setattr(advice_module, "ADVISE_TIMEOUT", 0.01)
    hass.data[DOSE_ADVISORS] = {
        "raising": {"advise": raising},
        "hanging": {"advise": hanging},
        "nonsense": {"advise": nonsense},
        "no_function": {"advise": None},
        "not_a_mapping": 42,
        "redsea": good,
    }
    report = await _test(hass, "i", 50)
    assert [a["source"] for a in report["advice"]] == ["redsea"]
    assert report["value"] == 50.0
    assert "Dose advisor raising failed" in caplog.text
    assert "Dose advisor hanging failed" in caplog.text


async def test_registry_of_the_wrong_type_is_ignored(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """Whatever sits under the shared key, a test is answered."""
    hass.data[DOSE_ADVISORS] = ["not", "a", "dict"]
    assert (await _test(hass, "i", 50))["advice"] == []


async def test_back_dated_test_gets_no_advice(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """The dosers work from the latest test: an older one only has a trend."""
    advisor, calls = _advisor([PROPOSAL])
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    await _test(hass, "i", 60, "2026-12-01T10:00:00+00:00")
    await _test(hass, "i", 50, "2026-12-08T10:00:00+00:00")
    calls.clear()

    report = await _test(hass, "i", 55, "2026-12-05T10:00:00+00:00")
    assert report["latest"] is False
    assert report["previous"]["value"] == 60.0
    assert report["trend"] == "down"
    assert report["advice"] == []
    assert calls == []


# =============================================================================
# dose_advice
# =============================================================================


async def test_dose_advice_reads_the_last_test(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """The advice can be asked again later, without recording anything."""
    advisor, calls = _advisor([PROPOSAL])
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    await _test(hass, "i", 60, "2026-12-01T10:00:00+00:00")
    await _test(hass, "i", 50, "2026-12-08T10:00:00+00:00")
    calls.clear()

    report = await hass.services.async_call(
        DOMAIN,
        "dose_advice",
        {"aquarium": "Reefer 425", "parameter": "i"},
        blocking=True,
        return_response=True,
    )
    assert isinstance(report, dict)
    assert report["value"] == 50.0
    assert report["trend"] == "down"
    assert cast(list[dict[str, Any]], report["advice"])[0]["proposed"] == 2.4
    assert calls == [("advise", "a1b2", "i")]
    assert len(entry.runtime_data.monitoring.tests_of("a1b2", "i")) == 2


async def test_dose_advice_of_a_chemistry_never_tested(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """Nothing tested: nothing to compare, and the dosers are not asked."""
    advisor, calls = _advisor([PROPOSAL])
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    report = await hass.services.async_call(
        DOMAIN,
        "dose_advice",
        {"aquarium": "a1b2", "parameter": "mg"},
        blocking=True,
        return_response=True,
    )
    assert isinstance(report, dict)
    assert report["value"] is None
    assert report["latest"] is False
    assert report["advice"] == []
    assert calls == []


async def test_dose_advice_needs_a_known_aquarium(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """An unknown aquarium is rejected like for the other actions."""
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN,
            "dose_advice",
            {"aquarium": "nope", "parameter": "i"},
            blocking=True,
            return_response=True,
        )


# =============================================================================
# dose_apply
# =============================================================================


async def _apply(hass: HomeAssistant, advice: str) -> dict[str, Any]:
    response = await hass.services.async_call(
        DOMAIN, "dose_apply", {"advice": advice}, blocking=True, return_response=True
    )
    assert isinstance(response, dict)
    return response


async def test_dose_apply_goes_back_to_its_advisor(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """The id of an advice leads back to the integration it came from."""
    redsea, redsea_calls = _advisor([PROPOSAL])
    other, other_calls = _advisor([])
    hass.data[DOSE_ADVISORS] = {"redsea": redsea, "aquamedic": other}

    result = await _apply(hass, "redsea:entry1:2:1765188000")
    assert result == {
        "advice": "redsea:entry1:2:1765188000",
        "applied": True,
        "status": "applied",
        "dose": 2.4,
        "message": None,
    }
    assert redsea_calls == [("apply", "entry1:2:1765188000")]
    assert other_calls == []


@pytest.mark.parametrize(
    ("answer", "applied", "status"),
    [
        ({"applied": False, "status": "stale"}, False, "stale"),
        ({"applied": False, "status": "confirmed", "dose": 2.1}, False, "confirmed"),
        ({"applied": False, "status": "failed", "message": "offline"}, False, "failed"),
        ({"applied": True}, True, "applied"),  # status left out
        ({"applied": False, "status": "nonsense"}, False, "failed"),
        ({}, False, "failed"),
    ],
)
async def test_dose_apply_reports_how_it_ended(
    hass: HomeAssistant,
    saved: dict[str, Any],
    entry: MockConfigEntry,
    answer: dict[str, Any],
    applied: bool,
    status: str,
) -> None:
    """What the advisor answers comes back, tidied."""
    advisor, _ = _advisor([], applied=answer or {"applied": False})
    if not answer:
        advisor["apply"] = _returning("not a mapping")
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    result = await _apply(hass, "redsea:e:1:5")
    assert result["applied"] is applied
    assert result["status"] == status
    assert result["message"] == answer.get("message")


def _returning(value: Any) -> Any:
    async def apply(advice_id: str) -> Any:
        return value

    return apply


@pytest.mark.parametrize("advice", ["nobody:e:1:5", "redsea", "redsea:", ""])
async def test_dose_apply_unknown_advice(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry, advice: str
) -> None:
    """An id nobody answers for changes nothing."""
    advisor, calls = _advisor([])
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    result = await async_apply_advice(hass, advice)
    assert result["applied"] is False
    assert result["status"] == "unknown"
    assert calls == []


async def test_dose_apply_survives_a_failing_advisor(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """A doser that raises gives a failed answer, with what went wrong."""

    async def apply(advice_id: str) -> dict[str, Any]:
        raise RuntimeError("pump offline")

    hass.data[DOSE_ADVISORS] = {"redsea": {"apply": apply}}
    result = await _apply(hass, "redsea:e:1:5")
    assert result["applied"] is False
    assert result["status"] == "failed"
    assert result["message"] == "pump offline"


async def test_dose_apply_without_response_raises_when_not_applied(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """With nobody reading the answer, a refused dose is an error."""
    advisor, _ = _advisor([], applied={"applied": False, "status": "stale"})
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            DOMAIN, "dose_apply", {"advice": "redsea:e:1:5"}, blocking=True
        )
    assert err.value.translation_key == "dose_not_applied"
    assert err.value.translation_placeholders == {"status": "stale", "message": ""}

    # Applied: nothing to say
    advisor, calls = _advisor([])
    hass.data[DOSE_ADVISORS] = {"redsea": advisor}
    assert (
        await hass.services.async_call(
            DOMAIN, "dose_apply", {"advice": "redsea:e:1:5"}, blocking=True
        )
        is None
    )
    assert calls == [("apply", "e:1:5")]
