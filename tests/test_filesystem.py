from pathlib import Path

from chapmap.filesystem import collision_safe_path, link_or_copy, safe_name


def test_safe_name_normalizes_text():
    assert safe_name(" Chapter 1: Introduction / Basics ") == "chapter_1_introduction_basics"


def test_collision_safe_path_adds_counter(tmp_path: Path):
    path = tmp_path / "file.pdf"
    path.write_text("x", encoding="utf-8")
    assert collision_safe_path(path) == tmp_path / "file_2.pdf"


def test_link_or_copy_copy_mode(tmp_path: Path):
    src = tmp_path / "source.txt"
    dst = tmp_path / "out" / "source.txt"
    src.write_text("content", encoding="utf-8")
    result, mode = link_or_copy(src, dst, "copy")
    assert result.read_text(encoding="utf-8") == "content"
    assert mode == "copy"
