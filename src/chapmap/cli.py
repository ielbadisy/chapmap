"""Command-line interface for chapmap."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console

from chapmap import __version__
from chapmap.group import group_chapters
from chapmap.inspect import inspect_references
from chapmap.report import write_report
from chapmap.split import split_books


app = typer.Typer(help="Split PDF books into chapter files and group chapters by topic.")
console = Console()


def version_callback(value: bool) -> None:
    if value:
        console.print(f"chapmap {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", callback=version_callback, help="Show version and exit."
    ),
) -> None:
    """Organize private reference PDFs without modifying source files."""


@app.command("inspect")
def inspect_cmd(
    references: Path = typer.Argument(
        ..., exists=True, file_okay=False, help="Folder containing reference PDFs."
    ),
    out: Path = typer.Option(Path("PLAN.md"), "--out", help="Inspection plan path."),
    min_book_pages: int = typer.Option(
        80, "--min-book-pages", min=1, help="Minimum pages for likely books."
    ),
) -> None:
    """Inspect a references folder and write a processing plan."""
    result = inspect_references(references, out, min_book_pages)
    console.print(f"detected={len(result['pdfs'])} plan={result['out']}")


@app.command("split")
def split_cmd(
    references: Path = typer.Argument(
        ..., exists=True, file_okay=False, help="Folder containing reference PDFs."
    ),
    out: Path = typer.Option(..., "--out", help="Output folder for processed references."),
    min_book_pages: int = typer.Option(
        80, "--min-book-pages", min=1, help="Minimum pages for likely books."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Write indexes/reports without chapter PDFs."
    ),
) -> None:
    """Split likely PDF books into chapter files when reliable outlines exist."""
    result = split_books(references, out, min_book_pages, dry_run)
    console.print(f"sources={len(result['sources'])} chapters={len(result['chapters'])} out={out}")


@app.command("group")
def group_cmd(
    books: Path = typer.Argument(
        ..., exists=True, file_okay=False, help="Folder containing chapter PDFs."
    ),
    out: Path = typer.Option(..., "--out", help="Output folder for topic groups."),
    mode: str = typer.Option("symlink", "--mode", help="Grouping mode: symlink or copy."),
    topics: Optional[Path] = typer.Option(None, "--topics", help="Custom topics YAML."),
    overrides: Optional[Path] = typer.Option(None, "--overrides", help="Manual assignment YAML."),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Write reports without linking/copying PDFs."
    ),
) -> None:
    """Group chapter PDFs into conservative topic folders."""
    result = group_chapters(books, out, mode, topics, overrides, dry_run)
    console.print(
        f"assignments={len(result['assignments'])} groups={len(result['topic_groups'])} out={out}"
    )


@app.command("report")
def report_cmd(
    grouped: Path = typer.Argument(
        ..., exists=True, file_okay=False, help="Topic grouped chapter folder."
    ),
) -> None:
    """Create or show the grouping report path."""
    report = write_report(grouped)
    console.print(f"report={report}")


if __name__ == "__main__":
    app()
