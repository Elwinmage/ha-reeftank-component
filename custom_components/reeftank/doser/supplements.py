"""Supplements of the heads of the third-party dosers, from reeftech-catalog.

The pumps know nothing of what they dose: the supplement of a head is a
choice kept by reeftank (DoserStore). The list is the supplements section of
reeftech-catalog, the one the redsea and aquamedic integrations read for the
ReefDose and the Reefdoser EVO, set up with the other dosing sections
(dosing_catalog.py): downloaded releases merged with the built-in snapshot
``catalog_builtin_supplements/`` and the user folders, served with its
visuals on the websocket (``reeftank/dosing/catalog``, section
``supplements``), so the card draws the bottles without the redsea
integration.

A supplement is described to the card in the same shape as the redsea
``supplement`` attribute, so the ReefDose head of the card draws it unchanged.
"""

from __future__ import annotations

from typing import Any, Final

from homeassistant.core import HomeAssistant

from ..catalog_pack import Layer, build_view
from ..catalog_runtime import builtin_dir, get_updater
from ..catalog_tables import PARAMETERS
from ..const import DOMAIN
from ..dosing_catalog import SUPPLEMENTS_CATALOG

# Option of the supplement select when no supplement is set
NO_SUPPLEMENT: Final[str] = "none"
# uid the card reads as "no supplement" (the redsea one for an empty head)
NO_SUPPLEMENT_UID: Final[str] = "null"

# Kinds a single head cannot dose: a bundle spreads over several ReefDose
# heads in a ratio only the ReefDose firmware applies.
_LEFT_OUT_KINDS: Final[frozenset[str]] = frozenset({"bundle"})

# Short names of the catalog that are not the id of what they raise
_ELEMENTS: Final[dict[str, str]] = {"n": "no3", "p": "po4", "iod": "i"}

# Built-in snapshot, read once when the integration is imported (Home
# Assistant imports custom integrations in its executor): used until the
# catalog is loaded.
_BUILTIN_VIEW: Final[dict[str, Any]] = build_view(
    [
        Layer(
            "builtin",
            builtin_dir(SUPPLEMENTS_CATALOG),
            f"/{DOMAIN}_catalog{SUPPLEMENTS_CATALOG.suffix}/builtin",
            "builtin",
        )
    ],
    SUPPLEMENTS_CATALOG.section,
)


def _catalog_items(hass: HomeAssistant | None) -> dict[str, dict[str, Any]]:
    """Catalog entries by catalog id (loaded catalog, else built-in snapshot)."""
    updater = (
        get_updater(hass, DOMAIN, SUPPLEMENTS_CATALOG.section)
        if hass is not None
        else None
    )
    items = updater.view.get("items") if updater is not None else None
    return items or _BUILTIN_VIEW.get("items", {})


def _entry(catalog_id: str, data: dict[str, Any]) -> dict[str, Any]:
    """A catalog entry in the shape of the redsea ``supplement`` attribute."""
    return {
        "uid": data.get("uid", catalog_id),
        "name": data.get("name"),
        "display_name": data.get("display_name"),
        "short_name": data.get("short_name"),
        "brand_name": data.get("brand"),
        "made_by_redsea": bool(data.get("made_by_redsea", False)),
        "fullname": data.get("fullname") or catalog_id,
        "sizes": list(data.get("sizes") or []),
        "is_name_editable": False,
    }


def supplements(hass: HomeAssistant | None) -> list[dict[str, Any]]:
    """Every supplement a head can dose, sorted by full name."""
    entries = [
        _entry(catalog_id, data)
        for catalog_id, data in _catalog_items(hass).items()
        if data.get("kind") not in _LEFT_OUT_KINDS
    ]
    return sorted(entries, key=lambda e: e["fullname"])


def supplement_by_uid(
    hass: HomeAssistant | None, uid: str | None
) -> dict[str, Any] | None:
    """The supplement of a uid, or None."""
    if not uid:
        return None
    return next((s for s in supplements(hass) if s["uid"] == uid), None)


def supplement_target(
    hass: HomeAssistant | None, uid: str | None
) -> tuple[str, float | None] | None:
    """What a supplement raises: the parameter, and by how much 1 mL raises
    it in 100 L when its label tells it (verified catalog data). None when
    it is not one the assisted dosing regulates, or raises several."""
    data = next(
        (
            data
            for catalog_id, data in _catalog_items(hass).items()
            if uid and data.get("uid", catalog_id) == uid
        ),
        None,
    )
    if data is None:
        return None
    if data.get("verified"):
        for effect in data.get("effects") or []:
            if effect["parameter"] in PARAMETERS:
                return effect["parameter"], float(effect["per_ml_per_100l"])
    short = str(data.get("short_name") or "").strip().lower()
    for name in (str(data.get("kind")), _ELEMENTS.get(short, short)):
        if name in PARAMETERS:
            return name, None
    return None


def supplement_by_fullname(
    hass: HomeAssistant | None, fullname: str
) -> dict[str, Any] | None:
    """The supplement of a full name (the option of the select), or None."""
    return next((s for s in supplements(hass) if s["fullname"] == fullname), None)


def unknown_supplement(uid: str) -> dict[str, Any]:
    """A supplement set on a head that the catalog no longer lists.

    Kept as is rather than dropped: a catalog release removing an entry must
    not empty the heads using it. The card draws the generic bottle.
    """
    return {
        "uid": uid,
        "name": uid,
        "display_name": uid,
        "short_name": uid[:8],
        "brand_name": "",
        "made_by_redsea": False,
        "fullname": uid,
        "sizes": [],
        "is_name_editable": False,
    }
