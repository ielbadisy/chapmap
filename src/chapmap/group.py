"""Topic grouping workflow."""

from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

from chapmap.filesystem import ensure_dir, link_or_copy
from chapmap.indexes import (
    read_csv,
    write_assignments_index,
    write_topic_groups_index,
)
from chapmap.topics import classify_chapter, load_overrides, load_topics


ADMIN_PATTERNS = (
    "front matter",
    "index",
    "bibliography",
    "references",
    "appendix",
    "answers",
    "preface",
    "contents",
    "glossary",
)


def group_chapters(
    input_dir: Path,
    out_dir: Path,
    mode: str = "symlink",
    topics_path: Path | None = None,
    overrides_path: Path | None = None,
    dry_run: bool = False,
) -> dict:
    if mode not in {"symlink", "copy"}:
        raise ValueError("mode must be 'symlink' or 'copy'")
    topics = load_topics(topics_path)
    overrides = load_overrides(overrides_path)
    index_dir = ensure_dir(out_dir / "00_index")
    chapters = _load_chapters(input_dir)
    assignments = []
    by_topic: dict[str, list[dict]] = defaultdict(list)
    link_modes = Counter()

    for idx, chapter in enumerate(chapters, start=1):
        chapter = _apply_admin_fallback(chapter, topics)
        assignment = classify_chapter(chapter, topics, overrides)
        source = Path(str(chapter["file_path"]))
        source_book_id = str(
            chapter.get("source_id") or source.parent.parent.name or source.parent.name
        )
        grouped_name = f"{source_book_id}__{source.name}"
        grouped_path = out_dir / assignment["topic_folder"] / grouped_name
        actual_mode = "dry_run"
        if not dry_run:
            grouped_path, actual_mode = link_or_copy(source, grouped_path, mode)
        link_modes[actual_mode] += 1
        row = {
            "assignment_id": f"A{idx:04d}",
            "source_book_id": source_book_id,
            "source_title": str(chapter.get("source_title") or source_book_id.replace("_", " ")),
            "chapter_title": str(chapter.get("chapter_title") or _title_from_filename(source)),
            "original_chapter_file": str(source),
            "topic_id": assignment["topic_id"],
            "topic_name": assignment["topic_name"],
            "grouped_file_path": str(grouped_path),
            "assignment_method": assignment["assignment_method"],
            "confidence": assignment["confidence"],
            "notes": assignment["notes"],
        }
        assignments.append(row)
        by_topic[assignment["topic_id"]].append(row)

    if not dry_run:
        for topic_id, rows in by_topic.items():
            _write_topic_readme(out_dir, topics[topic_id], rows)
    topic_rows = _topic_rows(topics, by_topic)
    write_topic_groups_index(index_dir / "topic_groups_index.csv", topic_rows)
    write_assignments_index(index_dir / "chapter_topic_assignments.csv", assignments)
    _write_grouping_report(
        index_dir / "grouping_report.md", assignments, by_topic, link_modes, dry_run
    )
    return {"assignments": assignments, "topic_groups": topic_rows}


def _load_chapters(input_dir: Path) -> list[dict]:
    index_candidates = [
        input_dir / "index" / "chapters_index.csv",
        input_dir.parent / "index" / "chapters_index.csv",
    ]
    for candidate in index_candidates:
        rows = read_csv(candidate)
        if rows:
            return _with_chapter_maps(rows, input_dir)
    pdfs = sorted(input_dir.glob("**/*.pdf"))
    rows = []
    for pdf in pdfs:
        rows.append(
            {
                "source_id": pdf.parent.parent.name
                if pdf.parent.name == "chapters"
                else pdf.parent.name,
                "chapter_number": _chapter_number(pdf),
                "chapter_title": _title_from_filename(pdf),
                "file_path": str(pdf),
            }
        )
    return _with_chapter_maps(rows, input_dir)


def _with_chapter_maps(rows: list[dict], input_dir: Path) -> list[dict]:
    maps_dir = input_dir.parent / "chapter_maps"
    if not maps_dir.exists():
        maps_dir = input_dir.parent.parent / "chapter_maps"
    maps = _read_maps(maps_dir)
    for row in rows:
        key = (str(row.get("source_id", "")), str(row.get("chapter_number", "")))
        if key in maps and maps[key].get("chapter_title"):
            row["chapter_title"] = maps[key]["chapter_title"]
    return rows


def _read_maps(maps_dir: Path) -> dict[tuple[str, str], dict[str, str]]:
    rows: dict[tuple[str, str], dict[str, str]] = {}
    if not maps_dir.exists():
        return rows
    for path in sorted(maps_dir.glob("*_chapter_map.csv")):
        with path.open(newline="", encoding="utf-8-sig") as handle:
            for row in csv.DictReader(handle):
                rows[(row.get("book", ""), row.get("chapter_number", ""))] = row
    return rows


def _apply_admin_fallback(chapter: dict, topics: dict) -> dict:
    title = str(chapter.get("chapter_title", "")).lower()
    file_name = Path(str(chapter.get("file_path", ""))).stem.lower()
    if any(pattern in f"{title} {file_name}" for pattern in ADMIN_PATTERNS):
        chapter = chapter.copy()
        chapter["_forced_topic"] = "uncertain_or_mixed"
        topics.setdefault(
            "uncertain_or_mixed",
            {"label": "Uncertain or Mixed", "folder": "zz_uncertain_or_mixed", "keywords": []},
        )
    return chapter


def _chapter_number(path: Path) -> str:
    match = re.match(r"^(\d+)", path.name)
    return match.group(1) if match else ""


def _title_from_filename(path: Path) -> str:
    stem = re.sub(r"^\d+[-_ ]*", "", path.stem)
    return stem.replace("-", " ").replace("_", " ").strip()


def _topic_rows(topics: dict, by_topic: dict[str, list[dict]]) -> list[dict]:
    rows = []
    for topic_id, assignments in sorted(
        by_topic.items(), key=lambda item: topics[item[0]].get("folder", item[0])
    ):
        topic = topics[topic_id]
        rows.append(
            {
                "topic_id": topic_id,
                "topic_name": topic.get("label", topic_id),
                "topic_folder": topic.get("folder", topic_id),
                "number_of_chapters": len(assignments),
                "main_keywords": "; ".join(topic.get("keywords", [])[:10]),
                "notes": "created from chapter index, chapter maps, and filenames",
            }
        )
    return rows


def _write_topic_readme(out_dir: Path, topic: dict, assignments: list[dict]) -> None:
    folder = ensure_dir(out_dir / topic.get("folder", "zz_uncertain_or_mixed"))
    rows = [
        f"| {_md(row['source_book_id'])} | {_md(Path(row['grouped_file_path']).name)} | "
        f"{_md(row['chapter_title'])} | {row['confidence']} | {_md(row['notes'])} |"
        for row in sorted(
            assignments, key=lambda item: (item["source_book_id"], item["original_chapter_file"])
        )
    ]
    low = [row for row in assignments if row["confidence"] in {"low", "uncertain"}]
    manual = "No specific low-confidence assignment in this folder."
    if low:
        manual = "\n".join(
            f"- {row['source_book_id']} / {Path(row['original_chapter_file']).name}: {row['notes']}"
            for row in low
        )
    content = [
        f"# Topic: {topic.get('label', 'Uncertain or Mixed')}",
        "",
        "## Purpose",
        "",
        "This folder regroups chapters by metadata, filenames, topic keywords, and manual overrides.",
        "",
        "## Included chapters",
        "",
        "| Source book | Chapter file | Detected title | Confidence | Notes |",
        "|---|---|---|---|---|",
        *rows,
        "",
        "## Common subtopics detected",
        "",
        *[f"- {keyword}" for keyword in topic.get("keywords", [])[:5]],
        "",
        "## Manual review notes",
        "",
        manual,
        "",
    ]
    (folder / "README.md").write_text("\n".join(content), encoding="utf-8")


def _write_grouping_report(
    path: Path,
    assignments: list[dict],
    by_topic: dict[str, list[dict]],
    link_modes: Counter,
    dry_run: bool,
) -> None:
    confidence_counts = Counter(row["confidence"] for row in assignments)
    uncertain = [row for row in assignments if row["confidence"] == "uncertain"]
    duplicate_basenames: dict[str, list[dict]] = defaultdict(list)
    for row in assignments:
        duplicate_basenames[Path(row["original_chapter_file"]).name].append(row)
    duplicate_lines = [
        f"- `{name}` appears in {len(items)} source folders: {', '.join(sorted(item['source_book_id'] for item in items)[:8])}"
        for name, items in sorted(duplicate_basenames.items())
        if len(items) > 1
    ] or ["- No repeated grouped filenames after source book prefixes."]
    manual_lines = [
        f"- `{topic_id}`: {len(items)} chapter(s), includes uncertain or low-confidence assignments"
        for topic_id, items in sorted(by_topic.items())
        if any(item["confidence"] in {"low", "uncertain"} for item in items)
    ] or ["- No topic group has low-confidence assignments."]
    report = [
        "# Grouping Report",
        "",
        "## Summary",
        "",
        f"- Dry run: {dry_run}",
        f"- Number of chapter PDFs inspected: {len(assignments)}",
        f"- Number of topic groups created: {len(by_topic)}",
        f"- Number of chapters assigned with high confidence: {confidence_counts.get('high', 0)}",
        f"- Number of chapters assigned with medium confidence: {confidence_counts.get('medium', 0)}",
        f"- Number of chapters assigned with low confidence: {confidence_counts.get('low', 0)}",
        f"- Number of chapters left uncertain: {confidence_counts.get('uncertain', 0)}",
        f"- Grouped file modes: {dict(link_modes)}",
        "",
        "## Uncertain chapters",
        "",
        *(
            [f"- `{row['original_chapter_file']}`: {row['notes']}" for row in uncertain]
            or ["- None."]
        ),
        "",
        "## Possible duplicate chapters",
        "",
        *duplicate_lines[:100],
        "",
        "## Suggested manual checks",
        "",
        *manual_lines,
        "",
    ]
    path.write_text("\n".join(report), encoding="utf-8")


def _md(value: str) -> str:
    return (value or "").replace("|", "\\|").replace("\n", " ")
