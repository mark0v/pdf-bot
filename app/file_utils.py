from __future__ import annotations

import re
from pathlib import Path

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}
SUPPORTED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/bmp",
    "image/gif",
}


def safe_filename(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", filename).strip("._")
    return cleaned or "image"


def deduplicate_path(path: Path) -> Path:
    if not path.exists():
        return path

    stem = path.stem
    suffix = path.suffix
    index = 1
    while True:
        candidate = path.with_name(f"{stem}_{index}{suffix}")
        if not candidate.exists():
            return candidate
        index += 1


def is_supported_document(filename: str, mime_type: str) -> bool:
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        return False
    if not mime_type:
        return True
    if mime_type == "application/octet-stream":
        return True
    return mime_type in SUPPORTED_MIME_TYPES or mime_type.startswith("image/")


def file_too_large_text(max_file_size_bytes: int) -> str:
    max_mb = max_file_size_bytes // (1024 * 1024)
    return f"File is too large. Limit: {max_mb} MB."
