from pathlib import Path

from typer.testing import CliRunner

from chapmap.cli import app


runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"], terminal_width=120)
    assert result.exit_code == 0
    assert "inspect" in result.output


def test_group_help():
    result = runner.invoke(app, ["group", "--help"], terminal_width=120)
    assert result.exit_code == 0
    assert "Group chapter PDFs" in result.output


def test_group_dry_run_without_topics_is_uncertain(tmp_path: Path):
    books = tmp_path / "books" / "book_a" / "chapters"
    books.mkdir(parents=True)
    (books / "01_intro.pdf").write_bytes(b"%PDF-1.4\n")
    out = tmp_path / "grouped"
    result = runner.invoke(app, ["group", str(tmp_path / "books"), "--out", str(out), "--dry-run"])
    assert result.exit_code == 0
    assignments = (out / "00_index" / "chapter_topic_assignments.csv").read_text(encoding="utf-8")
    assert "uncertain_or_mixed" in assignments
