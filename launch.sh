#!/usr/bin/env bash
# One-click launcher: install if needed, verify, and open the library catalog.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

if [[ ! -x .venv/bin/python ]]; then
  ./install.sh
fi
# shellcheck disable=SC1091
source .venv/bin/activate
export PYTHONPATH="$ROOT/src${PYTHONPATH:+:$PYTHONPATH}"
python -m emerald_library launch
