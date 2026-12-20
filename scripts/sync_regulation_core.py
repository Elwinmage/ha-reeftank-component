#!/usr/bin/env python3
"""Copy the dose regulation shared with ha-reefbeat-component.

The assisted dosing of the third-party dosers reeftank drives (Chihiros) uses
the computation of the ReefDose: ``regulation_core.py`` (into doser/) and
``catalog_tables.py`` (the parameters and water tests of the catalog, as the
regulation reads them). Their canonical copies are in ha-reefbeat-component.
The catalog client they read the catalog through (catalog_pack.py,
catalog_runtime.py, catalog_conversion.py) and its built-in snapshots come
from reeftech-catalog (its scripts/sync_client.py). Run from this
repository, with ha-reefbeat-component checked out next to it:

    python3 scripts/sync_regulation_core.py          # copy
    python3 scripts/sync_regulation_core.py --check  # fail if a copy differs
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components" / "reeftank"
SOURCE = ROOT.parent / "ha-reefbeat-component" / "custom_components" / "redsea"
# Copied with a header naming their source: name -> folder in reeftank
FILES = {
    "regulation_core.py": COMPONENT / "doser",
    "catalog_tables.py": COMPONENT,
}
SOURCE_TESTS = SOURCE.parents[1] / "tests"
TARGET_TESTS = ROOT / "tests"
MODULE_FROM = "custom_components.redsea import"
MODULE_TO = {
    "test_regulation_core.py": "custom_components.reeftank.doser import",
    "test_catalog_tables_unit.py": "custom_components.reeftank import",
}


def header(name: str, folder: str = "custom_components/redsea", note: str = "") -> str:
    return (
        f"# Generated from ha-reefbeat-component/{folder}/{name} "
        f"by scripts/sync_regulation_core.py{note}: do not edit this copy.\n"
    )


def _core_test() -> str:
    name = "test_regulation_core.py"
    text = (SOURCE_TESTS / name).read_text(encoding="utf-8")
    return header(name, "tests") + text.replace(MODULE_FROM, MODULE_TO[name])


def _tables_test() -> str:
    """The catalog_tables tests, without those of redsea's catalog_sections."""
    name = "test_catalog_tables_unit.py"
    text = (SOURCE_TESTS / name).read_text(encoding="utf-8")
    text = text[: text.index("def test_sections()")].rstrip() + "\n"
    text = text.replace(
        "from custom_components.redsea import catalog_sections as S\n", ""
    ).replace("from unittest.mock import MagicMock\n", "")
    return header(
        name, "tests", " (the catalog_sections tests left out)"
    ) + text.replace(MODULE_FROM, MODULE_TO[name])


def _expected() -> dict[Path, str]:
    """Every generated file and its expected content."""
    out: dict[Path, str] = {}
    for name, folder in FILES.items():
        out[folder / name] = header(name) + (SOURCE / name).read_text(encoding="utf-8")
    out[TARGET_TESTS / "test_regulation_core.py"] = _core_test()
    out[TARGET_TESTS / "test_catalog_tables_unit.py"] = _tables_test()
    return out


def main(argv: list[str]) -> int:
    check = "--check" in argv
    if not SOURCE.is_dir():
        print(f"{SOURCE} not checked out")
        return 1
    status = 0
    for path, content in _expected().items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == content:
            continue
        if check:
            print(f"{path.relative_to(ROOT)} differs from its source")
            status = 1
        else:
            path.write_text(content, encoding="utf-8")
            print(f"updated {path.relative_to(ROOT)}")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
