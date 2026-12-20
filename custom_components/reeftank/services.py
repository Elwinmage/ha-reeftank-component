"""Services: feeding, inventory and water tests from automations or scripts.

Recording a water test can answer with what to make of it (its trend, the
dose each doser proposes): see ``advice``.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

import homeassistant.helpers.config_validation as cv
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.util import dt as dt_util

from .advice import async_apply_advice, async_test_report
from .compat import vol
from .const import (
    ATTR_ADVICE,
    ATTR_AQUARIUM,
    ATTR_AT,
    ATTR_CHANNEL,
    ATTR_COUNT,
    ATTR_LINE_ID,
    ATTR_NEW_AT,
    ATTR_NOTE,
    ATTR_PARAMETER,
    ATTR_SIZE_CM,
    ATTR_SOURCE,
    ATTR_SPECIES,
    ATTR_VALUE,
    ATTR_WATER,
    CHANNEL_KH,
    CHANNELS,
    CHEMISTRIES,
    DOMAIN,
    FEED_MANUAL,
    SERVICE_DOSE_ADVICE,
    SERVICE_DOSE_APPLY,
    SERVICE_DOSER_SCHEDULE,
    SERVICE_FEED,
    SERVICE_LIVESTOCK_ADD,
    SERVICE_LIVESTOCK_REMOVE,
    SERVICE_MONITORING_CONFIGURE,
    SERVICE_MONITORING_RESET,
    SERVICE_WATER_TEST,
    SERVICE_WATER_TEST_DELETE,
    SERVICE_WATER_TEST_UPDATE,
)
from .doser import schedule as doser_schedule
from .feeding import default_kind
from .models import (
    LIVESTOCK_KINDS,
    MONITORING_SCHEMA,
    livestock_add,
    livestock_remove,
)

if TYPE_CHECKING:
    from . import ReefTankData

FEED_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_AQUARIUM): cv.string,
        vol.Optional(ATTR_SOURCE): cv.string,
    }
)

ADD_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_AQUARIUM): cv.string,
        vol.Optional(ATTR_WATER, default="main"): cv.string,
        vol.Required(ATTR_SPECIES): cv.string,
        vol.Optional(ATTR_COUNT, default=1): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=10000)
        ),
        vol.Optional("kind", default="fish"): vol.In(LIVESTOCK_KINDS),
        vol.Optional(ATTR_SIZE_CM): vol.All(
            [vol.Coerce(float)], vol.Length(min=2, max=2)
        ),
        vol.Optional(ATTR_NOTE): cv.string,
    }
)

REMOVE_SCHEMA = vol.All(
    vol.Schema(
        {
            vol.Required(ATTR_AQUARIUM): cv.string,
            vol.Optional(ATTR_LINE_ID): cv.string,
            vol.Optional(ATTR_SPECIES): cv.string,
            vol.Optional(ATTR_COUNT, default=1): vol.All(
                vol.Coerce(int), vol.Range(min=1, max=10000)
            ),
        }
    ),
    cv.has_at_least_one_key(ATTR_LINE_ID, ATTR_SPECIES),
)

# Same rules as the aquarium document, without the defaults: a call only
# changes what it names.
CONFIGURE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_AQUARIUM): cv.string,
        **{vol.Optional(str(k)): v for k, v in MONITORING_SCHEMA.schema.items()},
    }
)

RESET_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_AQUARIUM): cv.string,
        vol.Optional(ATTR_CHANNEL): vol.In((*CHANNELS, CHANNEL_KH)),
    }
)

WATER_TEST_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_AQUARIUM): cv.string,
        vol.Required(ATTR_PARAMETER): vol.In(CHEMISTRIES),
        vol.Required(ATTR_VALUE): vol.Coerce(float),
        vol.Optional(ATTR_AT): cv.datetime,
    }
)

# The last test of a chemistry, with its trend and the doses advised from it
DOSE_ADVICE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_AQUARIUM): cv.string,
        vol.Required(ATTR_PARAMETER): vol.In(CHEMISTRIES),
    }
)

# An advice is named by the id it came with
DOSE_APPLY_SCHEMA = vol.Schema({vol.Required(ATTR_ADVICE): cv.string})

# A recorded test is named by its chemistry and the date it was taken (to
# the second), as the chemistry sensor lists it.
WATER_TEST_UPDATE_SCHEMA = vol.All(
    vol.Schema(
        {
            vol.Required(ATTR_AQUARIUM): cv.string,
            vol.Required(ATTR_PARAMETER): vol.In(CHEMISTRIES),
            vol.Required(ATTR_AT): cv.datetime,
            vol.Optional(ATTR_VALUE): vol.Coerce(float),
            vol.Optional(ATTR_NEW_AT): cv.datetime,
        }
    ),
    cv.has_at_least_one_key(ATTR_VALUE, ATTR_NEW_AT),
)

WATER_TEST_DELETE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_AQUARIUM): cv.string,
        vol.Required(ATTR_PARAMETER): vol.In(CHEMISTRIES),
        vol.Required(ATTR_AT): cv.datetime,
    }
)


def _unknown_test(parameter: str, at: datetime) -> ServiceValidationError:
    return ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key="unknown_test",
        translation_placeholders={"parameter": parameter, "at": at.isoformat()},
    )


DOSER_SCHEDULE_SCHEMA = vol.Schema(
    {
        vol.Required("device_id"): cv.string,
        vol.Required("head"): vol.All(vol.Coerce(int), vol.Range(min=1, max=8)),
        vol.Required("schedule"): dict,
    }
)


def _runtime(hass: HomeAssistant) -> ReefTankData:
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        return entry.runtime_data
    raise ServiceValidationError(
        translation_domain=DOMAIN, translation_key="not_loaded"
    )


def _resolve(hass: HomeAssistant, data: ReefTankData, ref: str) -> str:
    """An aquarium id from its id, its name, or its device id."""
    if aquarium_id := data.store.find(ref):
        return aquarium_id
    device = dr.async_get(hass).async_get(ref)
    if device is not None:
        for domain, ident in device.identifiers:
            if domain == DOMAIN and data.store.get(ident) is not None:
                return ident
    raise ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key="unknown_aquarium",
        translation_placeholders={"aquarium": ref},
    )


@callback
def async_register_services(hass: HomeAssistant) -> None:
    """Register the services (once, at integration setup)."""

    async def handle_feed(call: ServiceCall) -> None:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        doc = data.store.get(aquarium_id) or {}
        source_id = call.data.get(ATTR_SOURCE)
        kind = FEED_MANUAL
        if source_id:
            sources = {s["id"]: s for s in doc.get("feeding", {}).get("sources", [])}
            source = sources.get(source_id)
            if source is None:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="unknown_source",
                    translation_placeholders={"source": source_id},
                )
            kind = source.get("kind") or default_kind(source["entity_id"])
        data.feeding.async_feed(aquarium_id, kind, source_id)

    async def handle_add(call: ServiceCall) -> None:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        doc: dict[str, Any] = data.store.get(aquarium_id) or {}
        livestock_add(
            doc,
            call.data[ATTR_WATER],
            call.data[ATTR_SPECIES],
            call.data[ATTR_COUNT],
            kind=call.data["kind"],
            size_cm=call.data.get(ATTR_SIZE_CM),
            note=call.data.get(ATTR_NOTE),
            added=dt_util.now().date().isoformat(),
        )
        await data.async_save(doc)

    async def handle_remove(call: ServiceCall) -> None:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        doc: dict[str, Any] = data.store.get(aquarium_id) or {}
        try:
            livestock_remove(
                doc,
                call.data[ATTR_COUNT],
                line_id=call.data.get(ATTR_LINE_ID),
                species=call.data.get(ATTR_SPECIES),
            )
        except KeyError as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_line",
                translation_placeholders={
                    "line": str(
                        call.data.get(ATTR_LINE_ID) or call.data.get(ATTR_SPECIES)
                    )
                },
            ) from err
        await data.async_save(doc)

    async def handle_configure(call: ServiceCall) -> None:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        doc: dict[str, Any] = data.store.get(aquarium_id) or {}
        changes = {k: v for k, v in call.data.items() if k != ATTR_AQUARIUM}
        doc["monitoring"] = {**doc["monitoring"], **changes}
        await data.async_save(doc)

    async def handle_reset(call: ServiceCall) -> None:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        await data.monitoring.async_reset(aquarium_id, call.data.get(ATTR_CHANNEL))

    async def handle_water_test(call: ServiceCall) -> ServiceResponse:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        parameter = call.data[ATTR_PARAMETER]
        at = call.data.get(ATTR_AT)
        at = dt_util.as_utc(at) if at is not None else dt_util.utcnow()
        data.monitoring.async_record_test(
            aquarium_id, parameter, call.data[ATTR_VALUE], at
        )
        if not call.return_response:
            return None
        # The caller wants to know what to make of the result
        return await async_test_report(
            hass, data, aquarium_id, parameter, at.timestamp()
        )

    async def handle_dose_advice(call: ServiceCall) -> ServiceResponse:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        return await async_test_report(
            hass, data, aquarium_id, call.data[ATTR_PARAMETER]
        )

    async def handle_dose_apply(call: ServiceCall) -> ServiceResponse:
        result = await async_apply_advice(hass, call.data[ATTR_ADVICE])
        if call.return_response:
            return result
        # Nobody reads the answer: a dose that was not applied must not pass
        # for one that was
        if not result["applied"]:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="dose_not_applied",
                translation_placeholders={
                    "status": result["status"],
                    "message": result["message"] or "",
                },
            )
        return None

    async def handle_doser_schedule(call: ServiceCall) -> ServiceResponse:
        data = _runtime(hass)
        device_id, head = call.data["device_id"], call.data["head"]
        pump = data.dosers.pumps.get(device_id)
        if pump is None or head not in pump.heads:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_doser_head",
                translation_placeholders={"device": device_id, "head": str(head)},
            )
        try:
            sent = await doser_schedule.async_write(
                hass, pump, head, call.data["schedule"]
            )
        except (ValueError, TypeError, KeyError) as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_doser_schedule",
                translation_placeholders={"error": str(err)},
            ) from err
        except Exception as err:
            # Bluetooth errors are not Home Assistant ones: say what failed
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="doser_schedule_not_sent",
                translation_placeholders={
                    "error": str(err) or type(err).__name__,
                },
            ) from err
        return {"schedule": sent} if call.return_response else None

    async def handle_water_test_update(call: ServiceCall) -> None:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        parameter = call.data[ATTR_PARAMETER]
        at = dt_util.as_utc(call.data[ATTR_AT])
        new_at = call.data.get(ATTR_NEW_AT)
        if not data.monitoring.async_update_test(
            aquarium_id,
            parameter,
            at,
            call.data.get(ATTR_VALUE),
            None if new_at is None else dt_util.as_utc(new_at),
        ):
            raise _unknown_test(parameter, at)

    async def handle_water_test_delete(call: ServiceCall) -> None:
        data = _runtime(hass)
        aquarium_id = _resolve(hass, data, call.data[ATTR_AQUARIUM])
        parameter = call.data[ATTR_PARAMETER]
        at = dt_util.as_utc(call.data[ATTR_AT])
        if not data.monitoring.async_delete_test(aquarium_id, parameter, at):
            raise _unknown_test(parameter, at)

    hass.services.async_register(DOMAIN, SERVICE_FEED, handle_feed, schema=FEED_SCHEMA)
    hass.services.async_register(
        DOMAIN, SERVICE_LIVESTOCK_ADD, handle_add, schema=ADD_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_LIVESTOCK_REMOVE, handle_remove, schema=REMOVE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_MONITORING_CONFIGURE,
        handle_configure,
        schema=CONFIGURE_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_MONITORING_RESET, handle_reset, schema=RESET_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_WATER_TEST,
        handle_water_test,
        schema=WATER_TEST_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_DOSE_ADVICE,
        handle_dose_advice,
        schema=DOSE_ADVICE_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_DOSE_APPLY,
        handle_dose_apply,
        schema=DOSE_APPLY_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_DOSER_SCHEDULE,
        handle_doser_schedule,
        schema=DOSER_SCHEDULE_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_WATER_TEST_UPDATE,
        handle_water_test_update,
        schema=WATER_TEST_UPDATE_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_WATER_TEST_DELETE,
        handle_water_test_delete,
        schema=WATER_TEST_DELETE_SCHEMA,
    )
