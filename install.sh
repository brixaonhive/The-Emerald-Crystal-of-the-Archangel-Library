#!/usr/bin/env bash
# Reproducible local installation for the Emerald Crystal library.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[convert,dev]"

if ! command -v tesseract >/dev/null 2>&1; then
  echo "Tesseract is not installed. Image OCR conversion needs the system package tesseract-ocr."
fi
if ! command -v pdftotext >/dev/null 2>&1; then
  echo "pdftotext is not installed. PDF conversion needs poppler-utils."
fi
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg is not installed. Animation OCR and image metadata need ffmpeg."
fi

echo "Installation complete. Launch with: ./launch.sh"
