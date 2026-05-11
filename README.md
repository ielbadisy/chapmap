# chapmap

`chapmap` is a Python CLI for organizing private reference PDFs. It can inspect a references folder, split PDF books into chapter-level files when reliable outlines exist, group chapter PDFs into user-defined topic folders, and write traceable CSV/Markdown reports.

It is topic-agnostic. The core package does not assume a subject taxonomy. Provide `--topics topics.yml` or `--overrides overrides.yml` when you want automatic grouping beyond `zz_uncertain_or_mixed`.

## What It Does Not Do

- It does not modify original PDFs.
- It does not summarize, rewrite, translate, paraphrase, or merge copyrighted content.
- It does not upload files anywhere.
- It does not force uncertain chapter boundaries.

## Installation

From PyPI:

```bash
pip install chapmap
```

For an isolated command-line installation:

```bash
pipx install chapmap
```

From GitHub:

```bash
pip install git+https://github.com/ielbadisy/chapmap.git
```

For development from a local checkout:

```bash
pip install -e .
```

For development:

```bash
pip install -e ".[dev]"
```

## Quick Start

```bash
chapmap inspect references/
chapmap split references/ --out processed_references/ --dry-run
chapmap group processed_references/books/ --out topic_grouped_chapters/ --topics examples/topics.yml --dry-run
chapmap report topic_grouped_chapters/
```

## Commands

```bash
chapmap inspect references/ --out PLAN.md
chapmap split references/ --out processed_references/ --dry-run
chapmap group processed_references/books/ --out topic_grouped_chapters/ --mode symlink --topics examples/topics.yml
chapmap report topic_grouped_chapters/
```

## Development

```bash
pytest
ruff check .
```

Release notes for maintainers are in [`docs/release.md`](docs/release.md).

## Benchmark

Run the synthetic workflow benchmark:

```bash
python benchmarks/run_synthetic_benchmark.py
```

See `docs/benchmark.md` for details.
