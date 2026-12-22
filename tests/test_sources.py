"""Measurement sources: chemistries measured by another integration (Seneye)."""

from __future__ import annotations

from typing import Any, cast

from conftest import sample_document, state_of
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.reeftank.const import DOMAIN
from custom_components.reeftank.models import validate_document
from custom_components.reeftank.sources import automatic_sources, measurement


def _seneye(hass: HomeAssistant) -> tuple[str, dict[str, str]]:
    """A Seneye device with its NH3, NH4, O2 and pH sensors."""
    seneye_entry = MockConfigEntry(domain="seneye", title="Seneye")
    seneye_entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=seneye_entry.entry_id,
        identifiers={("seneye", "acct_100001")},
        manufacturer="Seneye",
        model="Seneye Reef",
        name="Reef",
    )
    registry = er.async_get(hass)
    ids = {
        key: registry.async_get_or_create(
            "sensor",
            "seneye",
            f"acct_100001_{key}",
            config_entry=cast(Any, seneye_entry),
            device_id=device.id,
            suggested_object_id=f"reef_{key}",
        ).entity_id
        for key in ("nh3", "nh4", "o2", "ph")
    }
    return device.id, ids


async def _save(entry: MockConfigEntry, hass: HomeAssistant, **overrides: Any) -> None:
    await entry.runtime_data.async_save({**sample_document(**overrides), "id": "a1b2"})
    await hass.async_block_till_done()


def _placed(doc: dict[str, Any], device_id: str) -> dict[str, Any]:
    """The views of the sample document with a device element added."""
    views = doc["views"]
    views["front"]["elements"].append(
        {"id": "e9", "kind": "device", "device_id": device_id, "pos": [0.2, 0.5]}
    )
    return views


def test_schema_accepts_sources() -> None:
    """`monitoring.sources` takes an entity or None, per chemistry."""
    doc = validate_document(
        sample_document(monitoring={"sources": {"nh3": "sensor.reef_nh3", "o2": None}})
    )
    assert doc["monitoring"]["sources"] == {"nh3": "sensor.reef_nh3", "o2": None}
    assert validate_document(sample_document())["monitoring"]["sources"] == {}


async def test_seneye_placed_is_linked(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    """Placing a Seneye links its NH3/NH4/O2; the newest value wins."""
    device_id, ids = _seneye(hass)
    hass.states.async_set(ids["nh3"], "0.004", {"unit_of_measurement": "mg/L"})
    hass.states.async_set(ids["o2"], "6.8")
    doc = sample_document()
    await _save(entry, hass, views=_placed(doc, device_id))

    state = state_of(hass, "sensor.reefer_425_nh3")
    assert float(state.state) == 0.004
    assert state.attributes["source"] == "sensor"
    assert state.attributes["source_entity"] == ids["nh3"]
    assert state.attributes["measured_at"] is not None
    assert float(state_of(hass, "sensor.reefer_425_o2").state) == 6.8
    # Measured but unavailable: nothing to show yet
    assert state_of(hass, "sensor.reefer_425_nh4").state in ("unknown", "unavailable")
    # pH is a monitoring channel, never a chemistry source
    assert state_of(hass, "sensor.reefer_425_ca").attributes["source_entity"] is None

    # A new reading of the monitor updates the sensor at once
    hass.states.async_set(ids["nh3"], "0.031")
    await hass.async_block_till_done()
    assert float(state_of(hass, "sensor.reefer_425_nh3").state) == 0.031

    # A later hand test wins over an older reading...
    await hass.services.async_call(
        DOMAIN,
        "water_test",
        {"aquarium": "a1b2", "parameter": "nh3", "value": 0.01},
        blocking=True,
    )
    await hass.async_block_till_done()
    state = state_of(hass, "sensor.reefer_425_nh3")
    assert float(state.state) == 0.01 and state.attributes["source"] == "test"
    assert state.attributes["measurements"][-1]["value"] == 0.01

    # ...until the monitor measures again
    hass.states.async_set(ids["nh3"], "0.002", force_update=True)
    await hass.async_block_till_done()
    assert float(state_of(hass, "sensor.reefer_425_nh3").state) == 0.002


async def test_explicit_sources_win(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    """An entity set by hand wins; None turns the automatic link off."""
    device_id, ids = _seneye(hass)
    hass.states.async_set(ids["nh3"], "0.004")
    hass.states.async_set(ids["o2"], "6.8")
    hass.states.async_set("sensor.other_nh3", "0.02")
    doc = sample_document()
    await _save(
        entry,
        hass,
        views=_placed(doc, device_id),
        monitoring={"sources": {"nh3": "sensor.other_nh3", "o2": None}},
    )
    assert float(state_of(hass, "sensor.reefer_425_nh3").state) == 0.02
    assert state_of(hass, "sensor.reefer_425_o2").state in ("unknown", "unavailable")

    # Changing the source follows the new entity only
    await _save(
        entry,
        hass,
        views=_placed(sample_document(), device_id),
        monitoring={"sources": {}},
    )
    assert float(state_of(hass, "sensor.reefer_425_nh3").state) == 0.004
    hass.states.async_set("sensor.other_nh3", "0.5")
    await hass.async_block_till_done()
    assert float(state_of(hass, "sensor.reefer_425_nh3").state) == 0.004


async def test_not_placed_not_linked(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    """A Seneye that is not on a view of the aquarium is not used."""
    _, ids = _seneye(hass)
    hass.states.async_set(ids["nh3"], "0.004")
    await _save(entry, hass)
    state = state_of(hass, "sensor.reefer_425_nh3")
    assert state.state in ("unknown", "unavailable")
    assert state.attributes["source"] is None


def test_automatic_sources_order() -> None:
    """The first placed device wins; other platforms and disabled are left."""

    class Entry:
        def __init__(self, entity_id: str, device: str, unique: str, **kw: Any):
            self.entity_id = entity_id
            self.device_id = device
            self.unique_id = unique
            self.platform = kw.get("platform", "seneye")
            self.disabled_by = kw.get("disabled_by")

    entries = [
        Entry("sensor.b_nh3", "dev_b", "x_b_nh3"),
        Entry("sensor.a_nh3", "dev_a", "x_a_nh3"),
        Entry("sensor.a_o2", "dev_a", "x_a_o2", disabled_by="user"),
        Entry("sensor.c_nh4", "dev_c", "x_c_nh4", platform="other"),
        Entry("sensor.a_ph", "dev_a", "x_a_ph"),
    ]
    assert automatic_sources(entries, ["dev_a", "dev_b", "dev_c"]) == {  # type: ignore[arg-type]
        "nh3": "sensor.a_nh3"
    }


async def test_new_chemistries_exist(
    hass: HomeAssistant, saved: dict[str, Any], entry: MockConfigEntry
) -> None:
    """NH3, NH4 and O2 have a sensor each, in their unit."""
    assert (
        state_of(hass, "sensor.reefer_425_nh3").attributes["unit_of_measurement"]
        == "ppm"
    )
    assert state_of(hass, "sensor.reefer_425_nh4").attributes["reef_parameter"] == "nh4"
    assert (
        state_of(hass, "sensor.reefer_425_o2").attributes["unit_of_measurement"]
        == "mg/L"
    )


def test_measurement_needs_a_finite_number() -> None:
    """Only a finite numeric state is a measurement."""
    assert measurement(None, 3) is None
    for text in ("unavailable", "unknown", "", "abc", "nan", "inf", "-inf"):
        assert measurement(State("sensor.reef_nh3", text), 3) is None, text
    measured = measurement(State("sensor.reef_nh3", "0.00449"), 3)
    assert measured is not None
    assert measured.value == 0.004
    assert measured.entity_id == "sensor.reef_nh3"


def test_measurement_is_given_in_the_unit_of_the_chemistry() -> None:
    """ppb, ppm and mg/L are converted; an unknown unit is left alone."""

    def read(value: str, source: str | None, unit: str | None) -> float:
        attributes = {"unit_of_measurement": source} if source else {}
        measured = measurement(State("sensor.x", value, attributes), 3, unit)
        assert measured is not None
        return measured.value

    assert read("69.63", "ppb", "ppm") == 0.07
    assert read("0.0696", "ppm", "ppm") == 0.07
    assert read("6.8", "ppm", "mg/L") == 6.8
    assert read("0.06", "ppm", "ppb") == 60
    assert read("8.2", "dKH", "dKH") == 8.2
    assert read("0.02", None, "ppm") == 0.02
    assert read("69.63", "ppb", None) == 69.63


async def test_seneye_nh4_in_ppb(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """The NH4 of a Seneye, in ppb by default, is shown in ppm."""
    device_id, ids = _seneye(hass)
    hass.states.async_set(ids["nh4"], "69.63", {"unit_of_measurement": "ppb"})
    await _save(entry, hass, views=_placed(sample_document(), device_id))
    state = state_of(hass, "sensor.reefer_425_nh4")
    assert float(state.state) == 0.07
    assert state.attributes["unit_of_measurement"] == "ppm"
