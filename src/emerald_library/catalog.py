"""Read the plain-text edition catalog."""
from __future__ import annotations

import json
from pathlib import Path

from .paths import EDITION_DIR


def load_manifest() -> dict:
    path = EDITION_DIR / "MANIFEST.json"
    if not path.is_file():
        raise FileNotFoundError("plain-text edition manifest is missing; run convert.py")
    return json.loads(path.read_text(encoding="utf-8"))


def catalog_text() -> str:
    path = EDITION_DIR / "CATALOG.txt"
    if not path.is_file():
        raise FileNotFoundError("plain-text edition catalog is missing; run convert.py")
    return path.read_text(encoding="utf-8")


def item_text(source: str) -> str:
    manifest = load_manifest()
    for item in manifest.get("items", []):
        if item.get("source") == source:
            output = EDITION_DIR / item["output"]
            return Path(output).read_text(encoding="utf-8")
    raise KeyError(source)
