````md
# TASK: Build `chapmap` — A Python CLI Tool for Splitting PDF Books and Grouping Similar Chapters

## Objective

Build a reusable Python command-line tool named `chapmap`.

`chapmap` should help organize a folder of reference documents, especially PDF books, by:

1. inspecting a references folder,
2. identifying likely books, articles, slides, and unknown PDFs,
3. splitting PDF books into chapter-level PDF files,
4. creating metadata and index files,
5. grouping similar chapter PDFs into topic folders,
6. generating reports and README files,
7. documenting the workflow,
8. testing the implementation,
9. pushing the project to GitHub with progressive, meaningful commits.

The tool is for private research organization. It must not summarize, rewrite, translate, paraphrase, or merge copyrighted content.

---

# Repository Name

Use:

```text
chapmap
````

Suggested GitHub repository description:

```text
A Python CLI tool for splitting PDF books into chapter-level files and grouping similar chapters by topic.
```

---

# Core Philosophy

`chapmap` is not a writing tool.

It is a reference-organization tool.

It should:

* preserve original files,
* split books into chapter PDFs when possible,
* create traceable indexes,
* regroup similar chapters conservatively,
* support manual review,
* support dry runs,
* produce clear reports.

It should not:

* summarize book chapters,
* rewrite content,
* generate new book chapters,
* merge copyrighted materials,
* upload files anywhere,
* modify original PDFs.

---

# Required Commands

Implement the following CLI commands:

```bash
chapmap inspect references/
chapmap split references/ --out processed_references/
chapmap group processed_references/books/ --out topic_grouped_chapters/
chapmap report topic_grouped_chapters/
```

Also support:

```bash
chapmap --help
chapmap inspect --help
chapmap split --help
chapmap group --help
chapmap report --help
```

Use `typer` for the CLI.

---

# Recommended Stack

Use Python.

Required dependencies:

```text
typer
rich
pypdf
pandas
pyyaml
rapidfuzz
```

Optional dependency:

```text
pymupdf
```

Use optional imports for optional dependencies. The tool should not fail completely if `pymupdf` is unavailable.

---

# Package Structure

Create this structure:

```text
chapmap/
  pyproject.toml
  README.md
  LICENSE
  .gitignore
  CHANGELOG.md
  TASK.md
  src/
    chapmap/
      __init__.py
      cli.py
      inspect.py
      split.py
      group.py
      report.py
      pdf_utils.py
      metadata.py
      topics.py
      indexes.py
      filesystem.py
      config.py
      logging.py
  tests/
    test_filesystem.py
    test_topics.py
    test_indexes.py
    test_pdf_utils.py
    test_cli.py
  examples/
    README.md
    topics.yml
    overrides.yml
  docs/
    usage.md
    workflow.md
    safety.md
```

---

# Version

Start with:

```python
__version__ = "0.1.0"
```

---

# CLI Design

## 1. `chapmap inspect`

Command:

```bash
chapmap inspect references/
```

Purpose:

Inspect a folder and classify PDFs into:

* likely books,
* likely articles,
* likely slides,
* unknown PDFs.

Options:

```bash
chapmap inspect references/ \
  --out PLAN.md \
  --min-book-pages 80
```

Expected output:

```text
PLAN.md
```

The plan should include:

```md
# PLAN

## Input folder

## PDFs detected

## Likely books

## Likely articles

## Likely slides

## Unknown PDFs

## Proposed processing strategy

## Risks and manual checks
```

Classification heuristics:

A likely book has:

* page count >= `--min-book-pages`, default 80,
* or PDF outlines/bookmarks,
* or chapter-like headings,
* or title page / preface / index indicators.

A likely article has:

* fewer pages,
* abstract,
* DOI,
* journal-like structure.

A likely slide deck has:

* many landscape pages,
* short text per page,
* slide-like layout.

If uncertain, classify as `unknown`.

Do not split anything in `inspect`.

---

## 2. `chapmap split`

Command:

```bash
chapmap split references/ --out processed_references/
```

Purpose:

Split likely PDF books into chapter-level PDF files.

Options:

```bash
chapmap split references/ \
  --out processed_references/ \
  --min-book-pages 80 \
  --dry-run
```

Important behavior:

* Never modify original PDFs.
* Create outputs only under `processed_references/`.
* Prefer PDF outlines/bookmarks to detect chapters.
* If no reliable outline exists, use conservative heading detection.
* If boundaries are uncertain, do not force splitting unless documented.
* In dry-run mode, only generate proposed plan/report. Do not create chapter PDFs.

Output structure:

```text
processed_references/
  books/
    <book_id>/
      original_info.md
      chapters/
        00_front_matter.pdf
        01_introduction.pdf
        02_descriptive_statistics.pdf
        99_references.pdf
      extraction_notes.md
  articles/
  slides/
  misc/
  index/
    sources_index.csv
    chapters_index.csv
    processing_report.md
```

For each book, create:

```text
original_info.md
```

With:

```md
# Source Information

- Title:
- Author(s):
- Year:
- Original file:
- File type: PDF
- Number of pages:
- Detected table of contents: yes/no/partial
- Detected PDF bookmarks/outlines: yes/no

## Notes
```

For each book, create:

```text
extraction_notes.md
```

With:

```md
# Extraction Notes

## Extraction status

- Complete / Partial / Failed

## Chapter detection method

- PDF bookmarks:
- Table of contents:
- Text headings:
- Manual fallback:

## Problems detected

- Chapter boundaries uncertain:
- Missing pages:
- Duplicate pages:
- Front matter separated:
- Back matter separated:
- OCR needed:
- Other:

## Suggested manual checks
```

Create:

```text
processed_references/index/sources_index.csv
```

Columns:

```text
source_id,type,title,authors,year,original_file,page_count,processed_folder,status,notes
```

Create:

```text
processed_references/index/chapters_index.csv
```

Columns:

```text
chapter_id,source_id,chapter_number,chapter_title,page_start,page_end,file_path,detection_method,confidence,notes
```

---

## 3. `chapmap group`

Command:

```bash
chapmap group processed_references/books/ --out topic_grouped_chapters/
```

Purpose:

Regroup similar chapter PDFs into topic folders.

Options:

```bash
chapmap group processed_references/books/ \
  --out topic_grouped_chapters/ \
  --mode symlink \
  --topics examples/topics.yml \
  --overrides examples/overrides.yml \
  --dry-run
```

Supported modes:

```text
symlink
copy
```

Default:

```text
symlink
```

If symlink fails, fallback to copy and document the fallback in the grouping report.

Output structure:

```text
topic_grouped_chapters/
  00_index/
    topic_groups_index.csv
    chapter_topic_assignments.csv
    grouping_report.md
  01_descriptive_statistics/
    README.md
    book_a__02_descriptive_statistics.pdf
  02_probability_distributions/
    README.md
    book_b__03_random_variables.pdf
  zz_uncertain_or_mixed/
    README.md
```

Grouping should use:

1. `chapters_index.csv` if available,
2. chapter filename,
3. source book folder name,
4. optional first-page text extraction,
5. topic keyword dictionary,
6. fuzzy title similarity,
7. manual overrides.

Do not extract or store full chapter text.

If using text extraction, store at most short classification snippets or keywords.

---

# Default Topic Families

Create a default topic dictionary in `src/chapmap/topics.py`.

Use these initial topics:

```yaml
topics:
  introduction_to_biostatistics:
    label: "Introduction to Biostatistics"
    folder: "01_introduction_to_biostatistics"
    keywords:
      - introduction to biostatistics
      - biostatistics
      - medical statistics
      - health statistics
      - clinical data

  study_design_and_data_types:
    label: "Study Design and Data Types"
    folder: "02_study_design_and_data_types"
    keywords:
      - study design
      - clinical trial
      - cohort study
      - case-control
      - cross-sectional
      - data types
      - variables

  descriptive_statistics:
    label: "Descriptive Statistics"
    folder: "03_descriptive_statistics"
    keywords:
      - descriptive statistics
      - summary statistics
      - summarizing data
      - data description
      - central tendency
      - variability
      - dispersion
      - mean
      - median
      - standard deviation
      - quartile

  data_visualization:
    label: "Data Visualization"
    folder: "04_data_visualization"
    keywords:
      - data visualization
      - graphs
      - plots
      - histogram
      - boxplot
      - scatterplot
      - graphical display

  probability_foundations:
    label: "Probability Foundations"
    folder: "05_probability_foundations"
    keywords:
      - probability
      - probability theory
      - random experiment
      - conditional probability
      - bayes

  probability_distributions:
    label: "Probability Distributions"
    folder: "06_probability_distributions"
    keywords:
      - probability distribution
      - random variable
      - binomial
      - poisson
      - normal distribution
      - gaussian
      - exponential distribution
      - density
      - cumulative distribution

  sampling_and_sampling_distributions:
    label: "Sampling and Sampling Distributions"
    folder: "07_sampling_and_sampling_distributions"
    keywords:
      - sampling
      - sampling distribution
      - central limit theorem
      - standard error
      - sample size

  estimation_and_confidence_intervals:
    label: "Estimation and Confidence Intervals"
    folder: "08_estimation_and_confidence_intervals"
    keywords:
      - estimation
      - estimator
      - confidence interval
      - interval estimation
      - uncertainty

  hypothesis_testing:
    label: "Hypothesis Testing"
    folder: "09_hypothesis_testing"
    keywords:
      - hypothesis testing
      - significance test
      - p-value
      - type i error
      - type ii error
      - power
      - null hypothesis

  comparing_means:
    label: "Comparing Means"
    folder: "10_comparing_means"
    keywords:
      - t test
      - comparing means
      - analysis of variance
      - anova
      - paired test
      - two-sample test

  comparing_proportions:
    label: "Comparing Proportions"
    folder: "11_comparing_proportions"
    keywords:
      - comparing proportions
      - chi-square
      - fisher exact
      - contingency table
      - risk difference
      - relative risk

  correlation_and_association:
    label: "Correlation and Association"
    folder: "12_correlation_and_association"
    keywords:
      - correlation
      - association
      - covariance
      - pearson
      - spearman

  linear_regression:
    label: "Linear Regression"
    folder: "13_linear_regression"
    keywords:
      - linear regression
      - simple regression
      - multiple regression
      - least squares
      - linear model

  logistic_regression:
    label: "Logistic Regression"
    folder: "14_logistic_regression"
    keywords:
      - logistic regression
      - odds ratio
      - binary outcome
      - logit

  generalized_linear_models:
    label: "Generalized Linear Models"
    folder: "15_generalized_linear_models"
    keywords:
      - generalized linear model
      - glm
      - poisson regression
      - link function

  survival_analysis:
    label: "Survival Analysis"
    folder: "16_survival_analysis"
    keywords:
      - survival analysis
      - time-to-event
      - censoring
      - kaplan-meier
      - cox regression
      - hazard
      - restricted mean survival time

  missing_data:
    label: "Missing Data"
    folder: "17_missing_data"
    keywords:
      - missing data
      - imputation
      - multiple imputation
      - complete case
      - mcar
      - mar
      - mnar

  clinical_prediction_models:
    label: "Clinical Prediction Models"
    folder: "18_clinical_prediction_models"
    keywords:
      - prediction model
      - clinical prediction
      - risk prediction
      - prognostic model
      - diagnostic model

  machine_learning:
    label: "Machine Learning"
    folder: "19_machine_learning"
    keywords:
      - machine learning
      - random forest
      - support vector machine
      - neural network
      - classification
      - supervised learning

  model_validation_and_calibration:
    label: "Model Validation and Calibration"
    folder: "20_model_validation_and_calibration"
    keywords:
      - validation
      - calibration
      - discrimination
      - cross-validation
      - auc
      - brier score
      - external validation

  causal_inference:
    label: "Causal Inference"
    folder: "21_causal_inference"
    keywords:
      - causal inference
      - treatment effect
      - confounding
      - propensity score
      - instrumental variable
      - directed acyclic graph

  meta_analysis:
    label: "Meta-analysis"
    folder: "22_meta_analysis"
    keywords:
      - meta-analysis
      - systematic review
      - forest plot
      - heterogeneity
      - fixed effect
      - random effects
      - publication bias

  reproducible_research_with_r:
    label: "Reproducible Research with R"
    folder: "23_reproducible_research_with_r"
    keywords:
      - reproducible research
      - r markdown
      - quarto
      - workflow
      - reporting

  r_programming_and_workflows:
    label: "R Programming and Workflows"
    folder: "24_r_programming_and_workflows"
    keywords:
      - r programming
      - tidyverse
      - data wrangling
      - script
      - function
      - package

  ethics_reporting_and_interpretation:
    label: "Ethics, Reporting, and Interpretation"
    folder: "25_ethics_reporting_and_interpretation"
    keywords:
      - ethics
      - reporting
      - interpretation
      - reproducibility
      - transparency
      - guidelines

  uncertain_or_mixed:
    label: "Uncertain or Mixed"
    folder: "zz_uncertain_or_mixed"
    keywords: []
```

---

# Manual Override System

Support an optional YAML file:

```bash
chapmap group processed_references/books/ \
  --overrides overrides.yml
```

Example:

```yaml
manual_assignments:
  "rosner_biostatistics__03_descriptive_statistics.pdf": "descriptive_statistics"
  "altman_statistics_with_confidence__04_confidence_intervals.pdf": "estimation_and_confidence_intervals"
```

Manual overrides should always take priority over automatic classification.

---

# Topic YAML System

Support custom topics:

```bash
chapmap group processed_references/books/ \
  --topics topics.yml
```

Example:

```yaml
topics:
  survival_analysis:
    label: "Survival Analysis"
    folder: "16_survival_analysis"
    keywords:
      - survival analysis
      - censoring
      - kaplan-meier
      - cox
      - hazard
```

If no custom topics file is provided, use the built-in default topic dictionary.

---

# PDF Splitting Logic

Implement in `pdf_utils.py`.

Required functions:

```python
get_pdf_page_count(path: Path) -> int
get_pdf_outline(path: Path) -> list[dict]
split_pdf_by_ranges(input_pdf: Path, ranges: list[dict], out_dir: Path) -> list[Path]
is_pdf_readable(path: Path) -> bool
safe_pdf_title(path: Path) -> str
```

Chapter range format:

```python
{
    "chapter_number": "01",
    "chapter_title": "Introduction",
    "page_start": 10,
    "page_end": 35,
    "detection_method": "outline",
    "confidence": "high"
}
```

Important:

* Use zero-based internal page indexes.
* In CSV reports, clearly state whether page numbers are zero-based or one-based.
* Prefer one-based user-facing page numbers in reports.
* Do not modify original PDFs.

---

# Grouping Logic

Implement in `group.py` and `topics.py`.

Required functions:

```python
load_topics(path: Path | None) -> dict
load_overrides(path: Path | None) -> dict
classify_chapter(chapter_metadata: dict, topics: dict, overrides: dict) -> dict
group_chapters(input_dir: Path, out_dir: Path, mode: str, dry_run: bool) -> None
```

Classification output:

```python
{
    "topic_id": "descriptive_statistics",
    "topic_name": "Descriptive Statistics",
    "topic_folder": "03_descriptive_statistics",
    "assignment_method": "keyword_similarity",
    "confidence": "high",
    "notes": ""
}
```

Confidence rules:

* `high`: strong exact title or manual override.
* `medium`: good keyword match or fuzzy match.
* `low`: weak match.
* `uncertain`: no reliable match.

Uncertain chapters go to:

```text
zz_uncertain_or_mixed/
```

---

# Index and Report Files

Implement in `indexes.py` and `report.py`.

## Sources index

```text
processed_references/index/sources_index.csv
```

Columns:

```text
source_id,type,title,authors,year,original_file,page_count,processed_folder,status,notes
```

## Chapters index

```text
processed_references/index/chapters_index.csv
```

Columns:

```text
chapter_id,source_id,chapter_number,chapter_title,page_start,page_end,file_path,detection_method,confidence,notes
```

## Topic groups index

```text
topic_grouped_chapters/00_index/topic_groups_index.csv
```

Columns:

```text
topic_id,topic_name,topic_folder,number_of_chapters,main_keywords,notes
```

## Chapter topic assignments

```text
topic_grouped_chapters/00_index/chapter_topic_assignments.csv
```

Columns:

```text
assignment_id,source_book_id,source_title,chapter_title,original_chapter_file,topic_id,topic_name,grouped_file_path,assignment_method,confidence,notes
```

---

# README Generation for Topic Folders

Every topic folder must contain:

```text
README.md
```

Structure:

```md
# Topic: Descriptive Statistics

## Purpose

This folder regroups chapters dealing with descriptive statistics, data summaries, exploratory data analysis, and graphical/numerical description of health data.

## Included chapters

| Source book | Chapter file | Detected title | Confidence | Notes |
|---|---|---|---|---|

## Common subtopics detected

- Measures of central tendency
- Measures of dispersion
- Tables and graphs
- Distribution shape
- Outliers

## Manual review notes

Mention any uncertain chapter assignment.
```

Do not summarize chapter content.

Only explain grouping rationale.

---

# Documentation

Create:

```text
README.md
docs/usage.md
docs/workflow.md
docs/safety.md
examples/README.md
```

## README.md must include

* What `chapmap` does
* What it does not do
* Installation
* Quick start
* Commands
* Example workflow
* Safety and copyright note
* Development instructions

## Example installation section

````md
## Installation

```bash
pip install -e .
````

## Quick start

```bash
chapmap inspect references/
chapmap split references/ --out processed_references/
chapmap group processed_references/books/ --out topic_grouped_chapters/
chapmap report topic_grouped_chapters/
```

````

## docs/workflow.md

Explain:

1. put books in `references/`,
2. inspect,
3. review `PLAN.md`,
4. split,
5. inspect `processing_report.md`,
6. group chapters,
7. review topic folders,
8. manually correct with `overrides.yml`,
9. use grouped chapters to design original chapter blueprints.

## docs/safety.md

Explain clearly:

- original files are preserved,
- outputs are for private research organization,
- no summarization or rewriting is performed,
- no upload is performed,
- avoid redistributing copyrighted chapter PDFs.

---

# Tests

Use `pytest`.

Create tests for:

## Filesystem utilities

- safe folder names,
- safe file names,
- copy mode,
- symlink mode,
- collision-safe naming.

## Topic classification

- exact keyword match,
- fuzzy keyword match,
- manual override,
- uncertain fallback,
- custom topics YAML.

## Index writing

- sources index creation,
- chapters index creation,
- topic assignment index creation.

## PDF utilities

Create small synthetic PDFs for testing using `pypdf`.

Test:

- page count,
- splitting by page range,
- output PDF readability,
- invalid PDF handling.

## CLI

Use Typer test runner.

Test:

```bash
chapmap --help
chapmap inspect --help
chapmap group --help
````

Also test dry-run behavior.

---

# Quality Requirements

Before finishing, run:

```bash
python -m pip install -e ".[dev]"
pytest
python -m chapmap.cli --help
chapmap --help
```

If available, also run:

```bash
ruff check .
ruff format .
```

Add `ruff` to dev dependencies.

---

# `pyproject.toml`

Use modern packaging.

Include:

```toml
[project]
name = "chapmap"
version = "0.1.0"
description = "A Python CLI tool for splitting PDF books into chapter-level files and grouping similar chapters by topic."
readme = "README.md"
requires-python = ">=3.10"
license = { text = "MIT" }
authors = [
  { name = "Imad EL BADISY" }
]
dependencies = [
  "typer>=0.12",
  "rich>=13",
  "pypdf>=4",
  "pandas>=2",
  "pyyaml>=6",
  "rapidfuzz>=3"
]

[project.optional-dependencies]
dev = [
  "pytest",
  "ruff"
]

[project.scripts]
chapmap = "chapmap.cli:app"

[tool.ruff]
line-length = 100
```

---

# Git and Commit Strategy

Initialize a Git repository if not already initialized.

Commits should be progressive and meaningful.

Do not create fake or empty commits.

Do not make meaningless commits only to inflate the commit count.

Instead, split the work into small logical commits.

Suggested commit sequence:

```text
1. Initialize Python package structure
2. Add CLI skeleton with Typer commands
3. Add filesystem and naming utilities
4. Add PDF inspection utilities
5. Implement inspect command and PLAN.md generation
6. Implement PDF splitting from outline ranges
7. Add metadata and index writers
8. Implement split command outputs and reports
9. Add default topic dictionary
10. Add chapter classification and grouping logic
11. Add symlink/copy grouping modes
12. Add topic README generation
13. Add report command
14. Add examples for topics and overrides
15. Add documentation pages
16. Add unit tests for filesystem utilities
17. Add unit tests for topic classification
18. Add unit tests for PDF utilities
19. Add CLI tests
20. Run formatting and test fixes
21. Final README polish
```

After each meaningful milestone:

```bash
git add .
git commit -m "Meaningful commit message"
```

At the end:

```bash
git status
pytest
git log --oneline
```

Then push to GitHub.

---

# GitHub Push

If the repository already has a remote, use it.

Check:

```bash
git remote -v
```

If no remote exists, stop and print instructions for creating the GitHub repository manually.

Do not guess the remote URL.

Once the remote exists:

```bash
git branch -M main
git push -u origin main
```

---

# Development Workflow Required

Work in this order:

## Phase 1 — Planning

1. Inspect current folder.
2. Create or update `PLAN.md`.
3. Define implementation phases.
4. Commit the initial plan.

Commit:

```bash
git add PLAN.md TASK.md
git commit -m "Add implementation plan for chapmap"
```

## Phase 2 — Package skeleton

Create package structure, `pyproject.toml`, CLI skeleton, and README draft.

Commit:

```bash
git add .
git commit -m "Initialize chapmap package structure"
```

## Phase 3 — Core utilities

Implement:

* safe naming,
* path handling,
* CSV writing helpers,
* logging helpers.

Commit:

```bash
git add .
git commit -m "Add filesystem and indexing utilities"
```

## Phase 4 — PDF utilities

Implement:

* page count,
* outline extraction,
* PDF readability,
* splitting by ranges.

Commit:

```bash
git add .
git commit -m "Add PDF inspection and splitting utilities"
```

## Phase 5 — Inspect command

Implement:

```bash
chapmap inspect references/
```

Commit:

```bash
git add .
git commit -m "Implement reference folder inspection command"
```

## Phase 6 — Split command

Implement:

```bash
chapmap split references/ --out processed_references/
```

Commit:

```bash
git add .
git commit -m "Implement PDF book splitting command"
```

## Phase 7 — Topic grouping

Implement:

```bash
chapmap group processed_references/books/ --out topic_grouped_chapters/
```

Commit:

```bash
git add .
git commit -m "Implement topic grouping for chapter PDFs"
```

## Phase 8 — Reports

Implement:

```bash
chapmap report topic_grouped_chapters/
```

Commit:

```bash
git add .
git commit -m "Add grouping reports and topic README generation"
```

## Phase 9 — Tests

Add tests progressively.

Suggested commits:

```bash
git add tests/test_filesystem.py
git commit -m "Add tests for filesystem utilities"

git add tests/test_topics.py
git commit -m "Add tests for topic classification"

git add tests/test_pdf_utils.py
git commit -m "Add tests for PDF utilities"

git add tests/test_cli.py
git commit -m "Add CLI tests"
```

## Phase 10 — Documentation

Add and polish:

```text
README.md
docs/usage.md
docs/workflow.md
docs/safety.md
examples/README.md
```

Commit:

```bash
git add README.md docs examples
git commit -m "Add user documentation and examples"
```

## Phase 11 — Final quality pass

Run:

```bash
ruff format .
ruff check .
pytest
```

Fix issues.

Commit:

```bash
git add .
git commit -m "Polish code style and pass tests"
```

## Phase 12 — Push

Push only after tests pass.

```bash
git status
git log --oneline
git push -u origin main
```

---

# Safety Rules

The tool must never:

* modify original PDF files,
* delete source files,
* overwrite generated files without explicit safe handling,
* upload documents,
* summarize copyrighted books,
* create redistributed merged books,
* silently force uncertain chapter detection.

When uncertain, it should report uncertainty and require manual review.

---

# Minimum Acceptable Version

A successful first version must support:

```bash
chapmap --help
chapmap inspect references/
chapmap split references/ --out processed_references/ --dry-run
chapmap group processed_references/books/ --out topic_grouped_chapters/ --dry-run
```

And should include:

```text
README.md
pyproject.toml
tests/
docs/
examples/
```

---

# Final Deliverable

At the end, provide a concise final report containing:

1. repository structure,
2. commands implemented,
3. test results,
4. documentation files created,
5. number of commits made,
6. GitHub remote status,
7. any limitations or manual steps needed.

Do not claim the GitHub push succeeded unless it actually succeeded.

````

Use this as the Codex prompt after saving the file as `TASK.md`:

```text
Read TASK.md carefully and implement it progressively.

Create meaningful commits after each milestone. Do not create empty or fake commits. The goal is a clean commit history with many small, real implementation steps.

Build, test, document, and push the chapmap Python CLI tool to GitHub if a remote is configured. If no remote exists, stop at the push step and tell me exactly what remote command I need to run.
````

