# Dependencies

## Runtime

| Dependency | Required for | Notes |
| --- | --- | --- |
| Python 3.10+ | All library commands | Tested with CPython 3.12 |
| Python standard library | Gallery hashes, Traveler/Witness, One Ring recheck, catalog | No extra package |
| `cryptography` | `examples/emerald/emerald_demo.py` | AES-GCM continuity demo |

## Conversion

| Dependency | Required for | Notes |
| --- | --- | --- |
| Tesseract OCR (`tesseract-ocr`, English data) | Image and animation text extraction | Local only |
| FFmpeg / ffprobe | Animation frame extraction, band crops, and image metadata | System package |
| Poppler `pdftotext` | PDF conversion | Used when PDF items are present |

## Development and CI

| Dependency | Required for |
| --- | --- |
| `pytest` | Automated tests |
| `bandit` | Python security lint |
| `pip-audit` | Dependency vulnerability audit |
| `setuptools` / `build` | Package build |

Install everything used by this repository with:

```sh
./install.sh
```

System packages on Debian/Ubuntu:

```sh
sudo apt-get install -y tesseract-ocr tesseract-ocr-eng poppler-utils python3-venv
```
