"""Lightweight metadata helpers."""

from __future__ import annotations

from pathlib import Path

from chapmap.filesystem import safe_name


def source_id_from_path(path: Path) -> str:
    return safe_name(path.stem)
