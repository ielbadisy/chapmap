from pathlib import Path

from pypdf import PdfReader, PdfWriter

from chapmap.pdf_utils import get_pdf_page_count, is_pdf_readable, split_pdf_by_ranges


def make_pdf(path: Path, pages: int = 3) -> Path:
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=72, height=72)
    with path.open("wb") as handle:
        writer.write(handle)
    return path


def test_page_count_and_readability(tmp_path: Path):
    pdf = make_pdf(tmp_path / "sample.pdf", 2)
    assert is_pdf_readable(pdf)
    assert get_pdf_page_count(pdf) == 2


def test_split_pdf_by_ranges(tmp_path: Path):
    pdf = make_pdf(tmp_path / "sample.pdf", 3)
    outputs = split_pdf_by_ranges(
        pdf,
        [
            {
                "chapter_number": "01",
                "chapter_title": "Intro",
                "page_start": 0,
                "page_end": 1,
            }
        ],
        tmp_path / "chapters",
    )
    assert len(outputs) == 1
    assert len(PdfReader(str(outputs[0])).pages) == 2
