# Usage

## Inspect

```bash
chapmap inspect references/ --out PLAN.md
```

The inspect command classifies PDFs conservatively as likely books, articles, slides, or unknown files. It writes a Markdown plan and does not split files.

## Split

```bash
chapmap split references/ --out processed_references/ --dry-run
```

The split command uses PDF outlines when available. If no reliable outline exists, it records the uncertainty instead of forcing chapter extraction.

## Group

```bash
chapmap group processed_references/books/ --out topic_grouped_chapters/ --topics examples/topics.yml
```

The group command is topic-agnostic. Without `--topics` or `--overrides`, all chapters are assigned to `zz_uncertain_or_mixed`.

## Report

```bash
chapmap report topic_grouped_chapters/
```

