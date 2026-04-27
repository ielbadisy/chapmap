from pathlib import Path

from chapmap.indexes import read_csv, write_sources_index


def test_write_sources_index(tmp_path: Path):
    path = tmp_path / "sources_index.csv"
    write_sources_index(
        path,
        [
            {
                "source_id": "book",
                "type": "book",
                "title": "Book",
                "page_count": 10,
            }
        ],
    )
    rows = read_csv(path)
    assert rows[0]["source_id"] == "book"
    assert "authors" in rows[0]
