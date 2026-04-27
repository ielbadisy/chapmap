"""PDF inspection and splitting utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pypdf import PdfReader, PdfWriter

from chapmap.filesystem import ensure_dir, safe_name


def is_pdf_readable(path: Path) -> bool:
    try:
        reader = PdfReader(str(path))
        return len(reader.pages) >= 0
    except Exception:
        return False


def get_pdf_page_count(path: Path) -> int:
    reader = PdfReader(str(path))
    return len(reader.pages)


def safe_pdf_title(path: Path) -> str:
    try:
        reader = PdfReader(str(path))
        title = reader.metadata.title if reader.metadata else None
    except Exception:
        title = None
    return title.strip() if title else path.stem.replace("_", " ").replace("-", " ").strip()


def _flatten_outline(items: list[Any], reader: PdfReader) -> list[dict]:
    rows: list[dict] = []
    for item in items:
        if isinstance(item, list):
            rows.extend(_flatten_outline(item, reader))
            continue
        title = getattr(item, "title", None)
        if not title:
            continue
        try:
            page_index = reader.get_destination_page_number(item)
        except Exception:
            continue
        rows.append({"title": str(title), "page_index": page_index})
    return rows


def get_pdf_outline(path: Path) -> list[dict]:
    reader = PdfReader(str(path))
    try:
        outline = reader.outline
    except Exception:
        return []
    rows = _flatten_outline(outline, reader)
    rows.sort(key=lambda row: row["page_index"])
    return rows


def outline_to_ranges(path: Path) -> list[dict]:
    page_count = get_pdf_page_count(path)
    outline = get_pdf_outline(path)
    starts = []
    for row in outline:
        title = row["title"].strip()
        if title and row["page_index"] < page_count:
            starts.append((row["page_index"], title))
    unique_starts = []
    seen = set()
    for page_index, title in starts:
        if page_index in seen:
            continue
        seen.add(page_index)
        unique_starts.append((page_index, title))
    ranges = []
    for index, (start, title) in enumerate(unique_starts):
        end = unique_starts[index + 1][0] - 1 if index + 1 < len(unique_starts) else page_count - 1
        if end < start:
            continue
        ranges.append(
            {
                "chapter_number": f"{index + 1:02d}",
                "chapter_title": title,
                "page_start": start,
                "page_end": end,
                "detection_method": "outline",
                "confidence": "high",
            }
        )
    return ranges


def split_pdf_by_ranges(input_pdf: Path, ranges: list[dict], out_dir: Path) -> list[Path]:
    ensure_dir(out_dir)
    reader = PdfReader(str(input_pdf))
    outputs: list[Path] = []
    for item in ranges:
        start = int(item["page_start"])
        end = int(item["page_end"])
        if start < 0 or end >= len(reader.pages) or end < start:
            raise ValueError(f"Invalid page range for {input_pdf}: {start}-{end}")
        writer = PdfWriter()
        for page_index in range(start, end + 1):
            writer.add_page(reader.pages[page_index])
        number = str(item.get("chapter_number", len(outputs) + 1)).zfill(2)
        title = safe_name(str(item.get("chapter_title", "chapter")))
        output = out_dir / f"{number}_{title}.pdf"
        with output.open("wb") as handle:
            writer.write(handle)
        outputs.append(output)
    return outputs
