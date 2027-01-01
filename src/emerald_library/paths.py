"""Repository path helpers."""
from __future__ import annotations

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_DIR.parents[1]
EDITION_DIR = REPO_ROOT / "plain-text-edition"
GALLERY_SUMS = REPO_ROOT / "gallery" / "SHA256SUMS"
TRAVELER = REPO_ROOT / "research" / "p-vs-np" / "traveler_witness.py"
TRAVELER_BASELINE = REPO_ROOT / "research" / "p-vs-np" / "baseline.json"
EMERALD_DEMO = REPO_ROOT / "examples" / "emerald" / "emerald_demo.py"
ONE_RING = REPO_ROOT / "research" / "proof-of-tolkien" / "one_ring_recheck.py"
