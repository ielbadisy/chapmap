# AGENTS.md

## Project Purpose

`chapmap` organizes reference PDFs into chapter-level files and topic groups for private research organization.

## Safety Rules

- Never modify original PDFs.
- Never delete source files.
- Never summarize, rewrite, translate, paraphrase, or merge copyrighted content.
- Use `--dry-run` before operations that create many files.
- All generated files must go under explicit output folders.
- Put uncertain chapters in `zz_uncertain_or_mixed`.

## Common Commands

```bash
pip install -e ".[dev]"
pytest
ruff check .
chapmap inspect references/
chapmap split references/ --out processed_references/ --dry-run
chapmap group processed_references/books/ --out topic_grouped_chapters/ --dry-run
chapmap report topic_grouped_chapters/
```

## Definition of Done

- Tests pass.
- Reports are generated.
- Original files are unchanged.
- Uncertain results are clearly marked for manual review.

