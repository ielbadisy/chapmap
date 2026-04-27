"""Report command helpers."""

from __future__ import annotations

from pathlib import Path

from chapmap.indexes import read_csv


def write_report(input_dir: Path) -> Path:
    index_dir = input_dir / "00_index"
    assignments = read_csv(index_dir / "chapter_topic_assignments.csv")
    topics = read_csv(index_dir / "topic_groups_index.csv")
    report = index_dir / "grouping_report.md"
    if report.exists():
        return report
    lines = [
        "# Grouping Report",
        "",
        "## Summary",
        "",
        f"- Number of topic groups: {len(topics)}",
        f"- Number of chapter assignments: {len(assignments)}",
        "",
        "## Topic groups",
        "",
    ]
    for row in topics:
        lines.append(
            f"- `{row.get('topic_folder', '')}`: {row.get('number_of_chapters', '')} chapter(s)"
        )
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report
