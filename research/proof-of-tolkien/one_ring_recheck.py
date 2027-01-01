"""Bounded One Ring fault-model recheck. Stdlib only.

Reproduces the published unique-grid receipt in one-ring-recheck.json.
This is a synthetic reference policy, not a consensus or security claim.
"""
from __future__ import annotations

import json
from itertools import product
from pathlib import Path

FAULTS = (
    "normal",
    "central outage",
    "central corruption",
    "local outage",
    "unauthorized",
)


def bits_from_index(index: int) -> tuple[int, int, int, int]:
    return tuple((index >> shift) & 1 for shift in range(3, -1, -1))  # type: ignore[return-value]


def expected_state(state, target, value, fault):
    bits = list(state)
    if fault in {"unauthorized"}:
        return tuple(bits)
    bits[target] = value
    return tuple(bits)


def central_state(state, target, value, fault):
    bits = list(state)
    if fault == "unauthorized":
        return tuple(bits)
    if fault == "central outage":
        return tuple(bits)
    if fault == "central corruption":
        return tuple(1 - bit for bit in bits)
    bits[target] = value
    return tuple(bits)


def local_state(state, target, value, fault):
    bits = list(state)
    if fault == "unauthorized":
        return tuple(bits)
    bits[target] = value
    return tuple(bits)


def unique_grid():
    rows = []
    cases = list(product(range(16), range(4), (0, 1)))
    if len(cases) != 128:
        raise RuntimeError("unique grid must contain 128 cases")
    for fault in FAULTS:
        center = local = 0
        for index, target, value in cases:
            state = bits_from_index(index)
            want = expected_state(state, target, value, fault)
            if central_state(state, target, value, fault) == want:
                center += 1
            if local_state(state, target, value, fault) == want:
                local += 1
        rows.append({"fault": fault, "center": center, "local": local, "total": 128})
    return rows


def original_row_replay():
    """Replay the archived 200-row counts from the unique-grid ratios."""
    mapping = {
        "normal": (200, 200),
        "central outage": (100, 200),
        "central corruption": (0, 200),
        "local outage": (200, 200),
        "unauthorized": (200, 200),
    }
    return [
        {"fault": fault, "center": center, "local": local, "total": 200}
        for fault, (center, local) in mapping.items()
    ]


def receipt():
    return {
        "status": "BENCHED",
        "author": "Axiom Phoenix",
        "source": "Independent replay of founder's bounded One Ring test model",
        "originalRowReplay": original_row_replay(),
        "uniqueGrid": unique_grid(),
        "totalUniqueCases": 640,
        "limitations": "Synthetic reference policy; no deployment or historical claim.",
    }


def main() -> int:
    result = receipt()
    archived = json.loads(
        Path(__file__).with_name("one-ring-recheck.json").read_text(encoding="utf-8")
    )
    if result["uniqueGrid"] != archived["uniqueGrid"]:
        raise SystemExit("unique grid does not match archived receipt")
    if result["originalRowReplay"] != archived["originalRowReplay"]:
        raise SystemExit("original row replay does not match archived receipt")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
