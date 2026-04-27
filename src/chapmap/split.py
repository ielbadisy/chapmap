"""Book splitting workflow."""

from __future__ import annotations

from pathlib import Path

from chapmap.filesystem import ensure_dir, safe_name
from chapmap.indexes import write_chapters_index, write_sources_index
from chapmap.pdf_utils import (
    get_pdf_outline,
    get_pdf_page_count,
    is_pdf_readable,
    outline_to_ranges,
    safe_pdf_title,
    split_pdf_by_ranges,
)


def split_books(
    input_dir: Path, out_dir: Path, min_book_pages: int = 80, dry_run: bool = False
) -> dict:
    index_dir = ensure_dir(out_dir / "index")
    books_dir = ensure_dir(out_dir / "books")
    articles_dir = ensure_dir(out_dir / "articles")
    slides_dir = ensure_dir(out_dir / "slides")
    misc_dir = ensure_dir(out_dir / "misc")
    sources = []
    chapters = []
    report_lines = ["# Processing Report", "", f"- Dry run: {dry_run}", ""]
    for pdf in sorted(input_dir.glob("*.pdf")):
        if not is_pdf_readable(pdf):
            sources.append(_source_row(pdf, "unknown", "", "", "failed", "unreadable"))
            continue
        page_count = get_pdf_page_count(pdf)
        outline = get_pdf_outline(pdf)
        title = safe_pdf_title(pdf)
        source_id = safe_name(pdf.stem)
        if page_count >= min_book_pages or outline:
            kind = "book"
            processed_folder = books_dir / source_id
            ranges = outline_to_ranges(pdf)
            status = "planned" if dry_run else "partial"
            notes = "outline ranges detected" if ranges else "no reliable chapter boundaries"
            sources.append(
                _source_row(pdf, kind, title, page_count, str(processed_folder), status, notes)
            )
            if not dry_run:
                _write_book_notes(
                    processed_folder, pdf, title, page_count, bool(outline), bool(ranges), notes
                )
            if ranges:
                output_paths = (
                    []
                    if dry_run
                    else split_pdf_by_ranges(pdf, ranges, processed_folder / "chapters")
                )
                for idx, item in enumerate(ranges):
                    output_path = (
                        processed_folder
                        / "chapters"
                        / f"{item['chapter_number']}_{safe_name(item['chapter_title'])}.pdf"
                        if dry_run
                        else output_paths[idx]
                    )
                    chapters.append(
                        {
                            "chapter_id": f"{source_id}__{item['chapter_number']}",
                            "source_id": source_id,
                            "chapter_number": item["chapter_number"],
                            "chapter_title": item["chapter_title"],
                            "page_start": int(item["page_start"]) + 1,
                            "page_end": int(item["page_end"]) + 1,
                            "file_path": str(output_path),
                            "detection_method": item["detection_method"],
                            "confidence": item["confidence"],
                            "notes": "page numbers are one-based",
                        }
                    )
            report_lines.append(f"- `{pdf.name}`: {kind}, {page_count} pages, {notes}")
        else:
            kind = "article"
            folder = articles_dir if page_count < min_book_pages else misc_dir
            sources.append(
                _source_row(pdf, kind, title, page_count, str(folder), "skipped", "not split")
            )
            report_lines.append(f"- `{pdf.name}`: {kind}, {page_count} pages, not split")
    write_sources_index(index_dir / "sources_index.csv", sources)
    write_chapters_index(index_dir / "chapters_index.csv", chapters)
    (index_dir / "processing_report.md").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )
    ensure_dir(books_dir)
    ensure_dir(articles_dir)
    ensure_dir(slides_dir)
    ensure_dir(misc_dir)
    return {"sources": sources, "chapters": chapters}


def _source_row(
    pdf: Path,
    kind: str,
    title: str,
    page_count: int | str,
    processed_folder: str,
    status: str,
    notes: str,
) -> dict:
    return {
        "source_id": safe_name(pdf.stem),
        "type": kind,
        "title": title,
        "authors": "",
        "year": "",
        "original_file": str(pdf),
        "page_count": page_count,
        "processed_folder": processed_folder,
        "status": status,
        "notes": notes,
    }


def _write_book_notes(
    folder: Path,
    pdf: Path,
    title: str,
    page_count: int,
    has_outline: bool,
    has_ranges: bool,
    notes: str,
) -> None:
    ensure_dir(folder)
    (folder / "original_info.md").write_text(
        "\n".join(
            [
                "# Source Information",
                "",
                f"- Title: {title}",
                "- Author(s):",
                "- Year:",
                f"- Original file: {pdf}",
                "- File type: PDF",
                f"- Number of pages: {page_count}",
                f"- Detected table of contents: {'partial' if has_ranges else 'no'}",
                f"- Detected PDF bookmarks/outlines: {'yes' if has_outline else 'no'}",
                "",
                "## Notes",
                "",
                notes,
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (folder / "extraction_notes.md").write_text(
        "\n".join(
            [
                "# Extraction Notes",
                "",
                "## Extraction status",
                "",
                f"- {'Partial' if has_ranges else 'Failed'}",
                "",
                "## Chapter detection method",
                "",
                f"- PDF bookmarks: {'yes' if has_outline else 'no'}",
                "- Table of contents: no",
                "- Text headings: no",
                "- Manual fallback: no",
                "",
                "## Problems detected",
                "",
                f"- Chapter boundaries uncertain: {'no' if has_ranges else 'yes'}",
                "- Missing pages: unknown",
                "- Duplicate pages: unknown",
                "- Front matter separated: unknown",
                "- Back matter separated: unknown",
                "- OCR needed: unknown",
                "- Other:",
                "",
                "## Suggested manual checks",
                "",
                "- Verify ranges before relying on generated chapter PDFs.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
