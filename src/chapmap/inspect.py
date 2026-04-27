"""Reference folder inspection."""

from __future__ import annotations

from pathlib import Path

from chapmap.pdf_utils import get_pdf_outline, get_pdf_page_count, is_pdf_readable, safe_pdf_title


def inspect_references(
    input_dir: Path, out: Path = Path("PLAN.md"), min_book_pages: int = 80
) -> dict:
    pdfs = sorted(input_dir.glob("*.pdf"))
    rows = []
    for pdf in pdfs:
        if not is_pdf_readable(pdf):
            rows.append(
                {
                    "path": pdf,
                    "title": pdf.stem,
                    "pages": "",
                    "type": "unknown",
                    "notes": "unreadable",
                }
            )
            continue
        pages = get_pdf_page_count(pdf)
        outline = get_pdf_outline(pdf)
        title = safe_pdf_title(pdf)
        lower_name = pdf.name.lower()
        if pages >= min_book_pages or outline:
            kind = "book"
        elif any(term in lower_name for term in ["slides", "lecture", "deck"]):
            kind = "slides"
        elif pages < min_book_pages:
            kind = "article"
        else:
            kind = "unknown"
        notes = "outline detected" if outline else ""
        rows.append({"path": pdf, "title": title, "pages": pages, "type": kind, "notes": notes})
    out.write_text(render_plan(input_dir, rows, min_book_pages), encoding="utf-8")
    return {"pdfs": rows, "out": out}


def render_plan(input_dir: Path, rows: list[dict], min_book_pages: int) -> str:
    sections = {
        "Likely books": [row for row in rows if row["type"] == "book"],
        "Likely articles": [row for row in rows if row["type"] == "article"],
        "Likely slides": [row for row in rows if row["type"] == "slides"],
        "Unknown PDFs": [row for row in rows if row["type"] == "unknown"],
    }
    lines = [
        "# PLAN",
        "",
        "## Input folder",
        "",
        str(input_dir),
        "",
        "## PDFs detected",
        "",
        f"- Count: {len(rows)}",
        f"- Book page threshold: {min_book_pages}",
        "",
    ]
    for heading, items in sections.items():
        lines.extend([f"## {heading}", ""])
        if not items:
            lines.extend(["- None", ""])
            continue
        for row in items:
            lines.append(
                f"- `{row['path'].name}` ({row['pages']} pages): {row['title']} {row['notes']}".strip()
            )
        lines.append("")
    lines.extend(
        [
            "## Proposed processing strategy",
            "",
            "- Split likely books only when outlines provide conservative chapter boundaries.",
            "- Keep articles, slides, and unknown PDFs separate for manual review.",
            "",
            "## Risks and manual checks",
            "",
            "- Review unknown and unreadable PDFs manually.",
            "- Confirm chapter boundaries before using non-dry-run splitting.",
        ]
    )
    return "\n".join(lines) + "\n"
