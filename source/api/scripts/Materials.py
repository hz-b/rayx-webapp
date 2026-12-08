"""Shared material data and validation helpers."""

import json
from pathlib import Path
from typing import Any


_MATERIALS_PATH = (
    Path(__file__).resolve().parents[2] / "web" / "src" / "lib" / "Materials.json"
)
with _MATERIALS_PATH.open(encoding="utf-8") as materials_file:
    MATERIALS: dict[str, float] = json.load(materials_file)


def isMaterialAllowed(material: Any) -> bool:
    return isinstance(material, str) and material in MATERIALS
