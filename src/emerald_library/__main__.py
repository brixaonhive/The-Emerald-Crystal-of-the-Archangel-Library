"""Command-line entry point for the Emerald Crystal library."""
from __future__ import annotations

import argparse
import json
import sys

from .catalog import catalog_text, item_text, load_manifest
from .verify import verify_all


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="emerald-library",
        description="Launch and verify the Emerald Crystal / Library of Alexandria.",
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("catalog", help="Print the plain-text edition catalog")
    sub.add_parser("verify", help="Run gallery, research, and demo verification")
    sub.add_parser("status", help="Print edition counts and verification status")
    read = sub.add_parser("read", help="Print one converted item by source path")
    read.add_argument("source")
    sub.add_parser("launch", help="Verify the library and print the catalog summary")
    return parser


def launch() -> int:
    report = verify_all()
    manifest = load_manifest()
    counts = manifest.get("counts", {})
    print("The Emerald Crystal — Library of Alexandria")
    print("Plain-text edition items:", counts.get("items"))
    print("Converted:", counts.get("converted"))
    print("Omitted:", counts.get("omitted"))
    print("Failed:", counts.get("failed"))
    print("Verification:", "PASS" if report["ok"] else "FAIL")
    if not report["ok"]:
        print(json.dumps(report, indent=2, sort_keys=True))
        return 1
    print("Catalog: plain-text-edition/CATALOG.txt")
    print("Read an item with: python3 -m emerald_library read README.md")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    command = args.command or "launch"
    if command == "catalog":
        sys.stdout.write(catalog_text())
        return 0
    if command == "verify":
        report = verify_all()
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["ok"] else 1
    if command == "status":
        manifest = load_manifest()
        report = verify_all()
        print(
            json.dumps(
                {"edition": manifest.get("counts"), "verification_ok": report["ok"]},
                indent=2,
                sort_keys=True,
            )
        )
        return 0 if report["ok"] else 1
    if command == "read":
        sys.stdout.write(item_text(args.source))
        return 0
    return launch()


if __name__ == "__main__":
    raise SystemExit(main())
