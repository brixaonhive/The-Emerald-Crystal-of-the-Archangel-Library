#!/usr/bin/env bash
# Local defensive security checks. Does not print secret values.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export PATH="${ROOT}/.venv/bin:${HOME}/.local/bin:${PATH}"

echo "== bandit =="
bandit -q -ll -r src examples research scripts plain-text-edition -x tests

echo "== pip-audit =="
pip-audit -r requirements.txt

echo "== secret path scan =="
python3 - <<'PY'
import re
from pathlib import Path

root = Path(".").resolve()
skip = {".git", ".venv", "venv", "__pycache__", ".pytest_cache"}
patterns = [
    re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA |ENCRYPTED )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
]
flagged = []
for path in root.rglob("*"):
    if not path.is_file() or any(part in skip for part in path.parts):
        continue
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    if any(p.search(text) for p in patterns):
        flagged.append(path.relative_to(root).as_posix())
if flagged:
    print("Flagged paths:")
    for item in flagged:
        print(item)
    raise SystemExit(1)
print("No committed secret patterns found.")
PY
