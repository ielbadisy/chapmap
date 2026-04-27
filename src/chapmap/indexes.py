"""CSV index writers."""

from __future__ import annotations

import csv
from pathlib import Path

from chapmap.filesystem import ensure_dir


SOURCES_COLUMNS = [
    "source_id",
    "type",
    "title",
    "authors",
    "year",
    "original_file",
    "page_count",
    "processed_folder",
    "status",
    "notes",
]
CHAPTERS_COLUMNS = [
    "chapter_id",
    "source_id",
    "chapter_number",
    "chapter_title",
    "page_start",
    "page_end",
    "file_path",
    "detection_method",
    "confidence",
    "notes",
]
TOPIC_GROUPS_COLUMNS = [
    "topic_id",
    "topic_name",
    "topic_folder",
    "number_of_chapters",
    "main_keywords",
    "notes",
]
ASSIGNMENTS_COLUMNS = [
    "assignment_id",
    "source_book_id",
    "source_title",
    "chapter_title",
    "original_chapter_file",
    "topic_id",
    "topic_name",
    "grouped_file_path",
    "assignment_method",
    "confidence",
    "notes",
]


def write_csv(path: Path, rows: list[dict], columns: list[str]) -> Path:
    ensure_dir(path.parent)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})
    return path


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_sources_index(path: Path, rows: list[dict]) -> Path:
    return write_csv(path, rows, SOURCES_COLUMNS)


def write_chapters_index(path: Path, rows: list[dict]) -> Path:
    return write_csv(path, rows, CHAPTERS_COLUMNS)


def write_topic_groups_index(path: Path, rows: list[dict]) -> Path:
    return write_csv(path, rows, TOPIC_GROUPS_COLUMNS)


def write_assignments_index(path: Path, rows: list[dict]) -> Path:
    return write_csv(path, rows, ASSIGNMENTS_COLUMNS)
