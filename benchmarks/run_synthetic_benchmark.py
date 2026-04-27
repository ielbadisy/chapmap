#!/usr/bin/env python3
"""Run a small synthetic benchmark for the chapmap workflow.

The benchmark creates blank PDFs with outlines, then runs inspect, split, group,
and report on those synthetic files. It avoids real copyrighted documents while
still exercising the same filesystem, PDF, index, and grouping paths.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

from pypdf import PdfWriter

from chapmap.group import group_chapters
from chapmap.inspect import inspect_references
from chapmap.report import write_report
from chapmap.split import split_books


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a synthetic chapmap benchmark.")
    parser.add_argument("--books", type=int, default=3, help="Number of synthetic books.")
    parser.add_argument("--chapters", type=int, default=8, help="Chapters per synthetic book.")
    parser.add_argument("--pages-per-chapter", type=int, default=4, help="Pages per chapter.")
    parser.add_argument("--workdir", type=Path, default=Path("benchmarks/workdir"))
    parser.add_argument(
        "--keep-workdir", action="store_true", help="Keep generated benchmark files."
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.books < 1 or args.chapters < 1 or args.pages_per_chapter < 1:
        raise SystemExit("books, chapters, and pages-per-chapter must be positive integers")

    workdir = args.workdir
    if workdir.exists():
        shutil.rmtree(workdir)
    references = workdir / "references"
    processed = workdir / "processed_references"
    grouped = workdir / "topic_grouped_chapters"
    references.mkdir(parents=True)
    topics_path = workdir / "topics.yml"
    topics_path.write_text(_topics_yaml(), encoding="utf-8")

    metrics: dict[str, object] = {
        "books": args.books,
        "chapters_per_book": args.chapters,
        "pages_per_chapter": args.pages_per_chapter,
        "total_input_pages": args.books * args.chapters * args.pages_per_chapter,
    }

    timings = {}
    started = time.perf_counter()
    for book_index in range(1, args.books + 1):
        _write_synthetic_book(
            references / f"synthetic_book_{book_index:02d}.pdf",
            chapters=args.chapters,
            pages_per_chapter=args.pages_per_chapter,
        )
    timings["generate_seconds"] = time.perf_counter() - started

    timings["inspect_seconds"] = _time_call(
        inspect_references,
        references,
        workdir / "PLAN.md",
        max(1, args.pages_per_chapter),
    )
    timings["split_seconds"] = _time_call(
        split_books,
        references,
        processed,
        max(1, args.pages_per_chapter),
        False,
    )
    timings["group_seconds"] = _time_call(
        group_chapters,
        processed / "books",
        grouped,
        "copy",
        topics_path,
        None,
        False,
    )
    timings["report_seconds"] = _time_call(write_report, grouped)

    metrics["timings"] = {key: round(value, 4) for key, value in timings.items()}
    metrics["total_seconds"] = round(sum(timings.values()), 4)
    metrics["chapter_pdfs_created"] = len(list((processed / "books").glob("**/*.pdf")))
    metrics["grouped_pdfs_created"] = len(
        [path for path in grouped.glob("**/*.pdf") if "00_index" not in path.parts]
    )
    metrics["workdir"] = str(workdir)

    print(json.dumps(metrics, indent=2, sort_keys=True))
    if not args.keep_workdir:
        shutil.rmtree(workdir)
    return 0


def _time_call(function, *args) -> float:
    started = time.perf_counter()
    function(*args)
    return time.perf_counter() - started


def _write_synthetic_book(path: Path, chapters: int, pages_per_chapter: int) -> None:
    writer = PdfWriter()
    for _ in range(chapters * pages_per_chapter):
        writer.add_blank_page(width=612, height=792)
    for chapter_index in range(chapters):
        page_index = chapter_index * pages_per_chapter
        title = _chapter_title(chapter_index + 1)
        writer.add_outline_item(title, page_index)
    with path.open("wb") as handle:
        writer.write(handle)


def _chapter_title(index: int) -> str:
    titles = [
        "Foundations",
        "Core Methods",
        "Applications",
        "Advanced Methods",
    ]
    return f"Chapter {index:02d} {titles[(index - 1) % len(titles)]}"


def _topics_yaml() -> str:
    return """topics:
  foundations:
    label: "Foundations"
    folder: "01_foundations"
    keywords:
      - foundations
  methods:
    label: "Methods"
    folder: "02_methods"
    keywords:
      - methods
  applications:
    label: "Applications"
    folder: "03_applications"
    keywords:
      - applications
"""


if __name__ == "__main__":
    sys.exit(main())
