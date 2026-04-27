from pathlib import Path

from chapmap.topics import classify_chapter, load_overrides, load_topics


def test_default_topics_are_topic_agnostic():
    topics = load_topics()
    result = classify_chapter(
        {"chapter_title": "Descriptive Statistics", "file_path": "x.pdf"}, topics, {}
    )
    assert result["topic_id"] == "uncertain_or_mixed"
    assert result["assignment_method"] == "no_topics_configured"


def test_custom_topics_keyword_match(tmp_path: Path):
    topic_file = tmp_path / "topics.yml"
    topic_file.write_text(
        """
topics:
  methods:
    label: Methods
    folder: 01_methods
    keywords:
      - regression
""",
        encoding="utf-8",
    )
    result = classify_chapter(
        {"chapter_title": "Regression Methods", "file_path": "book__01_regression.pdf"},
        load_topics(topic_file),
        {},
    )
    assert result["topic_id"] == "methods"
    assert result["confidence"] == "high"


def test_manual_override(tmp_path: Path):
    override_file = tmp_path / "overrides.yml"
    override_file.write_text(
        """
manual_assignments:
  chapter.pdf: custom
""",
        encoding="utf-8",
    )
    topics = {
        "custom": {"label": "Custom", "folder": "01_custom", "keywords": []},
        "uncertain_or_mixed": {
            "label": "Uncertain",
            "folder": "zz_uncertain_or_mixed",
            "keywords": [],
        },
    }
    result = classify_chapter({"file_path": "chapter.pdf"}, topics, load_overrides(override_file))
    assert result["topic_id"] == "custom"
    assert result["assignment_method"] == "manual_override"
