#!/usr/bin/env python3
"""Reproducible plain-text conversion for the Emerald Crystal library.

Converts documents and readable items to UTF-8 .txt without summarizing or
rewriting owner content. Images and animations are processed with local OCR
when local Tesseract is available. Items with no extractable text are
recorded in the catalog with metadata. Suspected secrets or private personal
information are omitted from the text edition; only file paths are flagged.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITION = Path(__file__).resolve().parent
SKIP_DIR_NAMES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "plain-text-edition",
    "dist",
    "build",
    ".egg-info",
}
TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".py",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
    ".ini",
    ".cfg",
    ".csv",
    ".tsv",
    ".xml",
    ".rst",
    ".sh",
    ".bat",
    ".ps1",
    ".css",
    ".js",
    ".ts",
    ".c",
    ".h",
    ".cpp",
    ".rs",
    ".go",
    ".java",
    ".sql",
    ".sha256sums",
}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff"}
HTML_SUFFIXES = {".html", ".htm"}
NOTEBOOK_SUFFIXES = {".ipynb"}
PDF_SUFFIXES = {".pdf"}
OFFICE_SUFFIXES = {".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp"}
DATA_SUFFIXES = {".jsonl", ".ndjson"}

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA |ENCRYPTED )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z\-_]{20,}\b"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|"
        r"password|passwd|private[_-]?key)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]"
    ),
]
PII_PATTERNS = [
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    re.compile(r"\b(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b"),
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
]


class _HTMLTextExtractor(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._chunks: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs) -> None:  # noqa: ANN001
        if tag in {"script", "style"}:
            self._skip += 1
        elif tag in {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}:
            self._chunks.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self._skip:
            self._skip -= 1
        elif tag in {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}:
            self._chunks.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self._chunks.append(data)

    def text(self) -> str:
        return "".join(self._chunks)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def should_skip_dir(path: Path) -> bool:
    return path.name in SKIP_DIR_NAMES or path.name.endswith(".egg-info")


def iter_library_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        current = Path(dirpath)
        dirnames[:] = [name for name in dirnames if not should_skip_dir(current / name)]
        for name in filenames:
            files.append(current / name)
    return sorted(files, key=lambda p: rel(p))


def looks_binary(data: bytes) -> bool:
    if b"\x00" in data[:4096]:
        return True
    if not data:
        return False
    sample = data[:4096]
    # High ratio of non-text bytes.
    textish = sum(1 for b in sample if b in b"\t\n\r\f\b" or 32 <= b <= 126 or b >= 128)
    return (textish / len(sample)) < 0.85


def decode_text(data: bytes) -> str | None:
    for encoding in ("utf-8", "utf-8-sig", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return None


def flags_for_text(text: str) -> list[str]:
    flags: list[str] = []
    if any(p.search(text) for p in SECRET_PATTERNS):
        flags.append("suspected-secret")
    if any(p.search(text) for p in PII_PATTERNS):
        flags.append("suspected-private-personal-information")
    return flags


def header_block(source: str, digest: str, method: str, extra: dict | None = None) -> str:
    lines = [
        "EMERALD CRYSTAL PLAIN-TEXT EDITION",
        "Library of Alexandria / Official Archangel & Anarchist Library",
        f"SOURCE: {source}",
        f"SHA-256: {digest}",
        f"CONVERSION: {method}",
        "LICENSE: GNU Affero General Public License v3.0 (repository LICENSE)",
        "NOTE: Body text is a faithful conversion. It is not a summary or rewrite.",
    ]
    if extra:
        for key, value in extra.items():
            lines.append(f"{key}: {value}")
    lines.append("")
    lines.append("----- BEGIN CONVERTED CONTENT -----")
    lines.append("")
    return "\n".join(lines)


def footer_block() -> str:
    return "\n----- END CONVERTED CONTENT -----\n"


def write_txt(dest: Path, header: str, body: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    text = header + body
    if not text.endswith("\n"):
        text += "\n"
    text += footer_block()
    dest.write_text(text, encoding="utf-8", newline="\n")


def dest_for(source: Path) -> Path:
    relative = source.resolve().relative_to(ROOT)
    return EDITION / "items" / (relative.as_posix() + ".txt")


def convert_plain_text(path: Path, text: str, digest: str) -> dict:
    flags = flags_for_text(text)
    dest = dest_for(path)
    if flags:
        write_txt(
            dest,
            header_block(rel(path), digest, "omitted-sensitive", {"FLAGS": ",".join(flags)}),
            "Content omitted from the plain-text edition because the source path was flagged.\n",
        )
        return {
            "source": rel(path),
            "output": dest.relative_to(EDITION).as_posix(),
            "status": "omitted",
            "method": "omitted-sensitive",
            "sha256": digest,
            "flags": flags,
            "bytes": path.stat().st_size,
        }
    write_txt(dest, header_block(rel(path), digest, "utf-8-copy"), text)
    return {
        "source": rel(path),
        "output": dest.relative_to(EDITION).as_posix(),
        "status": "converted",
        "method": "utf-8-copy",
        "sha256": digest,
        "flags": [],
        "bytes": path.stat().st_size,
        "chars": len(text),
    }


def extract_html(text: str) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(text)
    parser.close()
    return parser.text()


def extract_notebook(text: str) -> str:
    notebook = json.loads(text)
    chunks: list[str] = []
    for index, cell in enumerate(notebook.get("cells", []), start=1):
        cell_type = cell.get("cell_type", "unknown")
        source = cell.get("source", "")
        if isinstance(source, list):
            source = "".join(source)
        chunks.append(f"----- CELL {index} ({cell_type}) -----\n{source}")
        for output in cell.get("outputs", []) or []:
            if "text" in output:
                out = output["text"]
                if isinstance(out, list):
                    out = "".join(out)
                chunks.append(f"----- OUTPUT -----\n{out}")
            data = output.get("data") or {}
            if "text/plain" in data:
                out = data["text/plain"]
                if isinstance(out, list):
                    out = "".join(out)
                chunks.append(f"----- OUTPUT text/plain -----\n{out}")
    return "\n\n".join(chunks)


def extract_pdf(path: Path) -> str:
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        raise RuntimeError("pdftotext is not installed")
    result = subprocess.run(
        [pdftotext, "-layout", "-enc", "UTF-8", str(path), "-"],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace") or "pdftotext failed")
    return result.stdout.decode("utf-8", "replace")


def _xml_texts(xml_bytes: bytes) -> str:
    text = xml_bytes.decode("utf-8", "replace")
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(text)


def extract_office(path: Path) -> str:
    suffix = path.suffix.lower()
    chunks: list[str] = []
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if suffix == ".docx":
            targets = [n for n in names if n.startswith("word/") and n.endswith(".xml")]
        elif suffix == ".xlsx":
            targets = [
                n
                for n in names
                if n.startswith("xl/") and n.endswith(".xml") and "theme" not in n
            ]
        elif suffix == ".pptx":
            targets = [n for n in names if n.startswith("ppt/slides/") and n.endswith(".xml")]
        else:
            targets = [n for n in names if n.endswith(".xml") or n == "content.xml"]
        for name in sorted(targets):
            text = _xml_texts(archive.read(name)).strip()
            if text:
                chunks.append(f"----- {name} -----\n{text}")
    return "\n\n".join(chunks)


def ocr_available() -> bool:
    return shutil.which("tesseract") is not None


WORD_RE = re.compile(r"[A-Za-z]{4,}")
KEEP_WORDS = {
    "ALEXANDRIA",
    "ANARCHY",
    "ANTI",
    "ARCHANGEL",
    "ASKED",
    "BOOK",
    "CASTLE",
    "CATALINA",
    "CHANGE",
    "CREATION",
    "DEFENDER",
    "DRAGON",
    "EMERALD",
    "EXACT",
    "FIRST",
    "FUCKING",
    "FULL",
    "GENESIS",
    "GUEST",
    "HUNTER",
    "LIBRARY",
    "MAGICAL",
    "MIXER",
    "MORDOR",
    "NEUTRAL",
    "PHOENICIAN",
    "QUAD",
    "RAINBOW",
    "RECURSIVE",
    "RULE",
    "SCREEN",
    "SENT",
    "SUNSINGER",
    "SURE",
    "TABLET",
    "TAKES",
    "THEM",
    "TITAN",
    "TOKEN",
    "URIEL",
    "VANISH",
    "WARLOCK",
    "WERE",
    "WINE",
    "WIPE",
    "WORLD",
    "ZERO",
}


def ocr_looks_readable(text: str) -> bool:
    tokens = {token.upper() for token in re.findall(r"[A-Za-z]{3,}", text)}
    return len(tokens & KEEP_WORDS) >= 2


def _word_score(text: str) -> int:
    return sum(len(word) for word in WORD_RE.findall(text))


def _ocr_once(image_path: Path, config: str = "") -> str:
    tesseract = shutil.which("tesseract")
    if not tesseract:
        return ""
    command = [tesseract, str(image_path), "stdout"]
    if config:
        command.extend(config.split())
    try:
        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
        )
    except Exception:  # noqa: BLE001
        return ""
    if result.returncode != 0:
        return ""
    return result.stdout or ""


def _ffmpeg_crop(path: Path, dest: Path, vf: str) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    result = subprocess.run(
        [ffmpeg, "-y", "-i", str(path), "-vf", vf, str(dest)],
        check=False,
        capture_output=True,
    )
    return result.returncode == 0 and dest.is_file()


def ocr_image(image_path: Path) -> str:
    import tempfile

    candidates = [
        _ocr_once(image_path),
        _ocr_once(image_path, "--psm 6"),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        top = tmp_path / "top.png"
        bottom = tmp_path / "bottom.png"
        if _ffmpeg_crop(image_path, top, "crop=iw:ih*0.22:0:0"):
            candidates.append(_ocr_once(top, "--psm 6"))
        if _ffmpeg_crop(image_path, bottom, "crop=iw:ih*0.25:0:ih*0.75"):
            candidates.append(_ocr_once(bottom, "--psm 6"))
    chunks: list[str] = []
    seen: set[str] = set()
    for text in candidates:
        cleaned = text.strip()
        if not cleaned or not ocr_looks_readable(cleaned):
            continue
        key = re.sub(r"\s+", " ", cleaned)
        if key in seen:
            continue
        seen.add(key)
        chunks.append(cleaned)
    if not chunks:
        return ""
    ranked = sorted(chunks, key=_word_score, reverse=True)
    primary = ranked[0]
    extras = [chunk for chunk in ranked[1:] if chunk not in primary]
    if extras:
        return primary + "\n\n" + "\n\n".join(extras)
    return primary


def load_frames(path: Path) -> list[Path]:
    suffix = path.suffix.lower()
    if suffix not in {".gif", ".webp"}:
        return [path]
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return [path]
    import tempfile

    tmp = Path(tempfile.mkdtemp(prefix="emerald-ocr-"))
    pattern = tmp / "frame-%03d.png"
    result = subprocess.run(
        [ffmpeg, "-y", "-i", str(path), str(pattern)],
        check=False,
        capture_output=True,
    )
    frames = sorted(tmp.glob("frame-*.png"))
    if result.returncode != 0 or not frames:
        return [path]
    return frames


def image_metadata(path: Path) -> dict:
    meta = {
        "filename": path.name,
        "bytes": path.stat().st_size,
        "suffix": path.suffix.lower(),
    }
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        result = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=codec_name,width,height,nb_frames",
                "-of",
                "json",
                str(path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            try:
                payload = json.loads(result.stdout)
                stream = (payload.get("streams") or [{}])[0]
                meta["format"] = stream.get("codec_name")
                meta["width"] = stream.get("width")
                meta["height"] = stream.get("height")
                frames = stream.get("nb_frames")
                meta["frames"] = int(frames) if frames not in {None, "N/A"} else 1
            except (json.JSONDecodeError, ValueError, TypeError) as exc:
                meta["image_error"] = str(exc)
        else:
            meta["image_error"] = result.stderr.strip() or "ffprobe failed"
    else:
        meta["image_error"] = "ffprobe unavailable"
    manifest_path = ROOT / "gallery" / "MANIFEST.json"
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            manifest = {}
        source = rel(path)
        for artifact in manifest.get("artifacts", []):
            if artifact.get("repository_filename") == source:
                meta["title"] = artifact.get("title")
                meta["manifest_id"] = manifest.get("id")
                break
        for export in manifest.get("derived_exports", []):
            if export.get("repository_filename") == source:
                meta["title"] = "Derived WebP export"
                meta["derived_from"] = export.get("derived_from")
                break
    return meta


def convert_image(path: Path, digest: str) -> dict:
    dest = dest_for(path)
    meta = image_metadata(path)
    extra = {k.upper(): v for k, v in meta.items() if v is not None}
    if not ocr_available():
        body = "No extractable text. Local OCR was unavailable.\n\nMETADATA\n" + json.dumps(
            meta, indent=2, sort_keys=True
        )
        write_txt(dest, header_block(rel(path), digest, "metadata-only", extra), body)
        return {
            "source": rel(path),
            "output": dest.relative_to(EDITION).as_posix(),
            "status": "omitted",
            "method": "metadata-only",
            "reason": "ocr-unavailable",
            "sha256": digest,
            "flags": [],
            "bytes": path.stat().st_size,
            "metadata": meta,
        }
    try:
        frames = load_frames(path)
        texts: list[str] = []
        try:
            for index, frame in enumerate(frames, start=1):
                extracted = ocr_image(frame).strip()
                if extracted:
                    if len(frames) == 1:
                        texts.append(extracted)
                    else:
                        texts.append(f"----- FRAME {index} -----\n{extracted}")
        finally:
            for frame in frames:
                if frame != path and frame.parent.name.startswith("emerald-ocr-"):
                    shutil.rmtree(frame.parent, ignore_errors=True)
                    break
        ocr_text = "\n\n".join(texts).strip()
        if ocr_text and not ocr_looks_readable(ocr_text):
            ocr_text = ""
    except Exception as exc:  # noqa: BLE001
        body = (
            "OCR failed. No rewritten description is supplied.\n\nMETADATA\n"
            + json.dumps(meta, indent=2, sort_keys=True)
            + f"\n\nERROR: {exc}\n"
        )
        write_txt(dest, header_block(rel(path), digest, "failed", extra), body)
        return {
            "source": rel(path),
            "output": dest.relative_to(EDITION).as_posix(),
            "status": "failed",
            "method": "ocr",
            "reason": str(exc),
            "sha256": digest,
            "flags": [],
            "bytes": path.stat().st_size,
            "metadata": meta,
        }
    flags = flags_for_text(ocr_text) if ocr_text else []
    if flags:
        write_txt(
            dest,
            header_block(rel(path), digest, "omitted-sensitive", extra | {"FLAGS": ",".join(flags)}),
            "OCR text omitted from the plain-text edition because the source path was flagged.\n",
        )
        return {
            "source": rel(path),
            "output": dest.relative_to(EDITION).as_posix(),
            "status": "omitted",
            "method": "ocr-omitted-sensitive",
            "sha256": digest,
            "flags": flags,
            "bytes": path.stat().st_size,
            "metadata": meta,
        }
    if not ocr_text:
        description = meta.get("title") or meta.get("filename")
        body = (
            "No extractable text was recovered by local OCR.\n"
            f"Description: {description}\n\nMETADATA\n"
            + json.dumps(meta, indent=2, sort_keys=True)
            + "\n"
        )
        write_txt(dest, header_block(rel(path), digest, "metadata-only", extra), body)
        return {
            "source": rel(path),
            "output": dest.relative_to(EDITION).as_posix(),
            "status": "converted",
            "method": "metadata-only",
            "reason": "no-extractable-text",
            "sha256": digest,
            "flags": [],
            "bytes": path.stat().st_size,
            "metadata": meta,
        }
    write_txt(dest, header_block(rel(path), digest, "local-ocr", extra), ocr_text + "\n")
    return {
        "source": rel(path),
        "output": dest.relative_to(EDITION).as_posix(),
        "status": "converted",
        "method": "local-ocr",
        "sha256": digest,
        "flags": [],
        "bytes": path.stat().st_size,
        "chars": len(ocr_text),
        "metadata": meta,
    }


def convert_one(path: Path) -> dict:
    digest = sha256_file(path)
    suffix = path.suffix.lower()
    name = path.name
    try:
        if suffix in IMAGE_SUFFIXES:
            return convert_image(path, digest)
        data = path.read_bytes()
        if suffix in PDF_SUFFIXES:
            text = extract_pdf(path)
            return convert_plain_text_with_method(path, text, digest, "pdftotext")
        if suffix in HTML_SUFFIXES:
            decoded = decode_text(data)
            if decoded is None:
                raise RuntimeError("HTML could not be decoded")
            return convert_plain_text_with_method(path, extract_html(decoded), digest, "html-text")
        if suffix in NOTEBOOK_SUFFIXES:
            decoded = decode_text(data)
            if decoded is None:
                raise RuntimeError("notebook could not be decoded")
            return convert_plain_text_with_method(
                path, extract_notebook(decoded), digest, "notebook-extract"
            )
        if suffix in OFFICE_SUFFIXES:
            return convert_plain_text_with_method(path, extract_office(path), digest, "office-xml")
        if suffix in TEXT_SUFFIXES or suffix in DATA_SUFFIXES or name in {
            "LICENSE",
            "SHA256SUMS",
            "Makefile",
            "Dockerfile",
        }:
            decoded = decode_text(data)
            if decoded is None:
                raise RuntimeError("text could not be decoded")
            return convert_plain_text(path, decoded, digest)
        if looks_binary(data):
            dest = dest_for(path)
            meta = {
                "filename": path.name,
                "bytes": path.stat().st_size,
                "suffix": suffix or "(none)",
            }
            body = (
                "No extractable text. Binary or media item recorded with metadata only.\n\n"
                + json.dumps(meta, indent=2, sort_keys=True)
                + "\n"
            )
            write_txt(dest, header_block(rel(path), digest, "metadata-only"), body)
            return {
                "source": rel(path),
                "output": dest.relative_to(EDITION).as_posix(),
                "status": "converted",
                "method": "metadata-only",
                "reason": "no-extractable-text",
                "sha256": digest,
                "flags": [],
                "bytes": path.stat().st_size,
                "metadata": meta,
            }
        decoded = decode_text(data)
        if decoded is None:
            raise RuntimeError("unrecognized file could not be decoded")
        return convert_plain_text(path, decoded, digest)
    except Exception as exc:  # noqa: BLE001
        dest = dest_for(path)
        write_txt(
            dest,
            header_block(rel(path), digest, "failed"),
            f"Conversion failed. Original file preserved.\nERROR: {exc}\n",
        )
        return {
            "source": rel(path),
            "output": dest.relative_to(EDITION).as_posix(),
            "status": "failed",
            "method": "failed",
            "reason": str(exc),
            "sha256": digest,
            "flags": [],
            "bytes": path.stat().st_size,
        }


def convert_plain_text_with_method(path: Path, text: str, digest: str, method: str) -> dict:
    record = convert_plain_text(path, text, digest)
    if record["status"] == "converted":
        record["method"] = method
        dest = EDITION / record["output"]
        body = dest.read_text(encoding="utf-8")
        body = body.replace("CONVERSION: utf-8-copy", f"CONVERSION: {method}", 1)
        dest.write_text(body, encoding="utf-8", newline="\n")
    return record


def write_catalog(records: list[dict], generated_at: str) -> None:
    converted = [r for r in records if r["status"] == "converted"]
    omitted = [r for r in records if r["status"] == "omitted"]
    failed = [r for r in records if r["status"] == "failed"]
    lines = [
        "EMERALD CRYSTAL / LIBRARY OF ALEXANDRIA",
        "PLAIN-TEXT EDITION CATALOG",
        f"Generated: {generated_at}",
        "License: GNU Affero General Public License v3.0",
        "Founder and creative direction: Brixa; Uriel, the Fucking Catalina Wine Mixer Archangel",
        "Media and archival work: Axiom Phoenix",
        "",
        "This catalog lists every converted library item. Original files remain in the repository.",
        "Owner content is converted faithfully and is not summarized or rewritten.",
        "",
        f"Items: {len(records)}",
        f"Converted: {len(converted)}",
        f"Omitted: {len(omitted)}",
        f"Failed: {len(failed)}",
        "",
        "===== ITEMS =====",
        "",
    ]
    for index, record in enumerate(records, start=1):
        lines.append(f"{index}. {record['source']}")
        lines.append(f"   status: {record['status']}")
        lines.append(f"   method: {record['method']}")
        lines.append(f"   sha256: {record['sha256']}")
        lines.append(f"   output: {record['output']}")
        if record.get("flags"):
            lines.append(f"   flags: {', '.join(record['flags'])}")
        if record.get("reason"):
            lines.append(f"   reason: {record['reason']}")
        title = (record.get("metadata") or {}).get("title")
        if title:
            lines.append(f"   title: {title}")
        lines.append("")
    if omitted:
        lines.append("===== OMITTED OR FLAGGED PATHS =====")
        lines.append("")
        for record in omitted:
            lines.append(f"- {record['source']}")
        lines.append("")
    if failed:
        lines.append("===== FAILED PATHS =====")
        lines.append("")
        for record in failed:
            lines.append(f"- {record['source']}: {record.get('reason', '')}")
        lines.append("")
    (EDITION / "CATALOG.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (EDITION / "INDEX.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_manifest(records: list[dict], generated_at: str) -> None:
    payload = {
        "edition": "plain-text-edition",
        "library": "The Emerald Crystal / Library of Alexandria",
        "generated_at": generated_at,
        "license": "AGPL-3.0",
        "converter": "plain-text-edition/convert.py",
        "counts": {
            "items": len(records),
            "converted": sum(1 for r in records if r["status"] == "converted"),
            "omitted": sum(1 for r in records if r["status"] == "omitted"),
            "failed": sum(1 for r in records if r["status"] == "failed"),
        },
        "ocr": {
            "engine": "tesseract" if ocr_available() else None,
            "available": ocr_available(),
        },
        "items": records,
        "flagged_paths": [r["source"] for r in records if r.get("flags")],
    }
    (EDITION / "MANIFEST.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def write_readme(records: list[dict], generated_at: str) -> None:
    converted = sum(1 for r in records if r["status"] == "converted")
    omitted = sum(1 for r in records if r["status"] == "omitted")
    failed = sum(1 for r in records if r["status"] == "failed")
    text = f"""EMERALD CRYSTAL PLAIN-TEXT EDITION
Library of Alexandria

This folder is a complete UTF-8 plain-text edition of the public Emerald library.
Original repository files are preserved outside this folder.

Generated: {generated_at}
Items: {len(records)}
Converted: {converted}
Omitted: {omitted}
Failed: {failed}

Reproduce:
  python3 plain-text-edition/convert.py

Catalog: CATALOG.txt
Index: INDEX.txt
Manifest: MANIFEST.json
Converted items: items/

Contributor attribution and the repository AGPL-3.0 license are preserved.
Suspected secrets or private personal information are not copied into this
edition; flagged paths, if any, are listed in the catalog and manifest.
"""
    (EDITION / "README.txt").write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(ROOT), help="Repository root")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if root != ROOT:
        raise SystemExit("This converter is bound to the repository that contains it.")
    items_dir = EDITION / "items"
    if items_dir.exists():
        shutil.rmtree(items_dir)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    records = [convert_one(path) for path in iter_library_files(ROOT)]
    write_catalog(records, generated_at)
    write_manifest(records, generated_at)
    write_readme(records, generated_at)
    counts = {
        "items": len(records),
        "converted": sum(1 for r in records if r["status"] == "converted"),
        "omitted": sum(1 for r in records if r["status"] == "omitted"),
        "failed": sum(1 for r in records if r["status"] == "failed"),
    }
    print(json.dumps(counts, indent=2, sort_keys=True))
    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
