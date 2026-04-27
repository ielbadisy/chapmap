"""Filesystem helpers for safe generated outputs."""

from __future__ import annotations

import re
import shutil
from pathlib import Path


SAFE_NAME_PATTERN = re.compile(r"[^a-zA-Z0-9._-]+")


def safe_name(value: str, default: str = "untitled") -> str:
    cleaned = SAFE_NAME_PATTERN.sub("_", value.strip().lower())
    cleaned = re.sub(r"_+", "_", cleaned).strip("._-")
    return cleaned or default


def safe_pdf_name(value: str, suffix: str = ".pdf") -> str:
    stem = safe_name(Path(value).stem)
    return f"{stem}{suffix}"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def collision_safe_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    parent = path.parent
    counter = 2
    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def link_or_copy(source: Path, destination: Path, mode: str = "symlink") -> tuple[Path, str]:
    ensure_dir(destination.parent)
    destination = collision_safe_path(destination)
    if mode not in {"symlink", "copy"}:
        raise ValueError("mode must be 'symlink' or 'copy'")
    if mode == "copy":
        shutil.copy2(source, destination)
        return destination, "copy"
    try:
        destination.symlink_to(source.resolve())
        return destination, "symlink"
    except OSError:
        shutil.copy2(source, destination)
        return destination, "copy_fallback"
