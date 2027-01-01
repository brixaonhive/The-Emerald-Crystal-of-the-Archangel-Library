"""Integrity and research-receipt verification for the public Emerald library."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from .paths import (
    EMERALD_DEMO,
    GALLERY_SUMS,
    ONE_RING,
    REPO_ROOT,
    TRAVELER,
    TRAVELER_BASELINE,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_gallery_hashes() -> dict:
    missing = []
    mismatched = []
    checked = 0
    for line in GALLERY_SUMS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, relative = line.split(None, 1)
        path = REPO_ROOT / relative
        checked += 1
        if not path.is_file():
            missing.append(relative)
            continue
        actual = sha256_file(path)
        if actual != digest:
            mismatched.append({"path": relative, "expected": digest, "actual": actual})
    extra = REPO_ROOT / "assets" / "emerald-crystal.png"
    extra_ok = extra.is_file() and sha256_file(extra) == (
        "80b7d67b3463fb3ec4d24aceb130f8fd0144e824dc8cea098ddc9cdd0098b3ff"
    )
    ok = not missing and not mismatched and extra_ok
    return {
        "ok": ok,
        "checked": checked,
        "missing": missing,
        "mismatched": mismatched,
        "recovered_crystal_ok": extra_ok,
    }


def run_python(script: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script)],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def verify_traveler() -> dict:
    result = run_python(TRAVELER)
    if result.returncode != 0:
        return {"ok": False, "error": result.stderr or result.stdout}
    observed = json.loads(result.stdout)
    expected = json.loads(TRAVELER_BASELINE.read_text(encoding="utf-8"))
    return {"ok": observed == expected, "observed": observed, "expected": expected}


def verify_one_ring() -> dict:
    result = run_python(ONE_RING)
    return {
        "ok": result.returncode == 0,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def verify_demo() -> dict:
    result = run_python(EMERALD_DEMO)
    if result.returncode != 0:
        return {"ok": False, "error": result.stderr or result.stdout}
    payload = json.loads(result.stdout)
    ok = (
        payload.get("mode") == "synthetic-only"
        and payload.get("rounds") == 1000
        and payload.get("altered_ciphertexts_rejected") == 1000
        and payload.get("replica_recovery") == "EXACT"
        and payload.get("no_valid_replica") == "UNKNOWN"
        and payload.get("fixture_sha256") == payload.get("restored_sha256")
    )
    return {"ok": ok, "receipt": payload}


def verify_all() -> dict:
    gallery = verify_gallery_hashes()
    traveler = verify_traveler()
    one_ring = verify_one_ring()
    demo = verify_demo()
    ok = gallery["ok"] and traveler["ok"] and one_ring["ok"] and demo["ok"]
    return {
        "ok": ok,
        "gallery": gallery,
        "traveler": traveler,
        "one_ring": {"ok": one_ring["ok"], "stderr": one_ring["stderr"]},
        "demo": demo,
    }
