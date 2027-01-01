"""Automated tests for the Emerald Crystal library assembly."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from emerald_library.catalog import load_manifest  # noqa: E402
from emerald_library.verify import (  # noqa: E402
    verify_demo,
    verify_gallery_hashes,
    verify_one_ring,
    verify_traveler,
)


def test_gallery_hashes_match():
    report = verify_gallery_hashes()
    assert report["ok"], report
    assert report["checked"] == 16


def test_traveler_baseline():
    report = verify_traveler()
    assert report["ok"], report
    assert report["observed"]["graphs"] == 4096
    assert report["observed"]["yes"] == 3324


def test_one_ring_receipt():
    report = verify_one_ring()
    assert report["ok"], report["stderr"]


def test_emerald_demo_receipt():
    report = verify_demo()
    assert report["ok"], report
    assert report["receipt"]["rounds"] == 1000


def test_plain_text_edition_manifest():
    manifest = load_manifest()
    assert manifest["counts"]["items"] >= 27
    assert manifest["counts"]["failed"] == 0
    sources = {item["source"] for item in manifest["items"]}
    assert "README.md" in sources
    assert "LICENSE" in sources
    assert "gallery/originals/emerald-cover.png" in sources
    readme = ROOT / "plain-text-edition" / "items" / "README.md.txt"
    text = readme.read_text(encoding="utf-8")
    assert "The Official Archangel & Anarchist Library" in text
    license_txt = ROOT / "plain-text-edition" / "items" / "LICENSE.txt"
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in license_txt.read_text(encoding="utf-8")


def test_original_files_preserved():
    assert (ROOT / "README.md").is_file()
    assert (ROOT / "gallery" / "originals" / "emerald-cover.png").is_file()
    assert (ROOT / "research" / "p-vs-np" / "traveler_witness.py").is_file()


def test_cli_launch():
    result = subprocess.run(
        [sys.executable, "-m", "emerald_library", "status"],
        cwd=ROOT,
        env={**dict(**{k: v for k, v in __import__("os").environ.items()}), "PYTHONPATH": str(SRC)},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["verification_ok"] is True


@pytest.mark.parametrize(
    "relative",
    [
        "plain-text-edition/convert.py",
        "plain-text-edition/CATALOG.txt",
        "plain-text-edition/MANIFEST.json",
        "launch.sh",
        "install.sh",
    ],
)
def test_required_project_files(relative):
    assert (ROOT / relative).is_file()
