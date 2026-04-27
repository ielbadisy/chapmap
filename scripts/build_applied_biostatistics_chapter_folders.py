#!/usr/bin/env python3
"""Build applied-biostatistics book chapter folders from grouped references."""

from __future__ import annotations

import csv
import os
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSIGNMENTS = ROOT / "topic_grouped_chapters" / "00_index" / "chapter_topic_assignments.csv"
OUT_DIR = ROOT / "applied_biostatistics_book_chapters"
INDEX_DIR = OUT_DIR / "00_index"


CHAPTERS = [
    {
        "id": "01",
        "folder": "01_introduction_to_biostatistics",
        "title": "Introduction to Biostatistics",
        "topics": {"01"},
        "purpose": "Scope of biostatistics, health-data questions, uncertainty, populations, samples, and variables.",
    },
    {
        "id": "02",
        "folder": "02_study_design_and_data_types",
        "title": "Study Design and Data Types",
        "topics": {"02"},
        "purpose": "Clinical, epidemiologic, and public-health study designs plus outcome, exposure, and variable types.",
    },
    {
        "id": "03",
        "folder": "03_data_management_and_reproducible_r_workflows",
        "title": "Data Management and Reproducible R Workflows",
        "topics": {"23", "24", "30"},
        "purpose": "Importing, cleaning, coding, documenting, and reproducing data workflows in R.",
    },
    {
        "id": "04",
        "folder": "04_descriptive_statistics",
        "title": "Descriptive Statistics",
        "topics": {"03"},
        "purpose": "Numerical summaries, distributions, baseline tables, and exploratory description of health data.",
    },
    {
        "id": "05",
        "folder": "05_data_visualization",
        "title": "Data Visualization",
        "topics": {"04"},
        "purpose": "Graphical summaries, exploratory plots, and publication-oriented statistical graphics.",
    },
    {
        "id": "06",
        "folder": "06_probability_foundations",
        "title": "Probability Foundations",
        "topics": {"05"},
        "purpose": "Probability, conditional probability, risk, odds, rates, sensitivity, specificity, and Bayes-style reasoning.",
    },
    {
        "id": "07",
        "folder": "07_probability_distributions",
        "title": "Probability Distributions",
        "topics": {"06"},
        "purpose": "Random variables and common biomedical probability distributions.",
    },
    {
        "id": "08",
        "folder": "08_sampling_sampling_distributions_and_uncertainty",
        "title": "Sampling, Sampling Distributions, and Uncertainty",
        "topics": {"07"},
        "purpose": "Sampling variability, standard errors, sampling distributions, resampling, bootstrap, and uncertainty.",
    },
    {
        "id": "09",
        "folder": "09_estimation_and_confidence_intervals",
        "title": "Estimation and Confidence Intervals",
        "topics": {"08"},
        "purpose": "Point estimates, interval estimates, confidence intervals, and precision of biomedical estimates.",
    },
    {
        "id": "10",
        "folder": "10_hypothesis_testing_and_p_values",
        "title": "Hypothesis Testing and P-values",
        "topics": {"09"},
        "purpose": "Null hypotheses, p-values, test statistics, error rates, power, and interpretation.",
    },
    {
        "id": "11",
        "folder": "11_comparing_groups_means_and_continuous_outcomes",
        "title": "Comparing Groups: Means and Continuous Outcomes",
        "topics": {"10", "28"},
        "purpose": "One-sample, two-sample, paired, ANOVA, multisample, and nonparametric comparisons for continuous outcomes.",
    },
    {
        "id": "12",
        "folder": "12_comparing_groups_proportions_and_categorical_outcomes",
        "title": "Comparing Groups: Proportions and Categorical Outcomes",
        "topics": {"11"},
        "purpose": "Proportions, contingency tables, categorical tests, risk ratios, and odds ratios.",
    },
    {
        "id": "13",
        "folder": "13_correlation_and_simple_association",
        "title": "Correlation and Simple Association",
        "topics": {"12"},
        "purpose": "Correlation, covariance, scatterplots, and simple bivariate association.",
    },
    {
        "id": "14",
        "folder": "14_linear_regression",
        "title": "Linear Regression",
        "topics": {"13"},
        "purpose": "Simple and multiple linear regression, adjustment, diagnostics, and interpretation.",
    },
    {
        "id": "15",
        "folder": "15_logistic_regression",
        "title": "Logistic Regression",
        "topics": {"14"},
        "purpose": "Binary, ordinal, and multinomial logistic regression with applied interpretation.",
    },
    {
        "id": "16",
        "folder": "16_generalized_linear_models",
        "title": "Generalized Linear Models",
        "topics": {"15"},
        "purpose": "Generalized linear models for count, rate, and non-normal outcome data.",
    },
    {
        "id": "17",
        "folder": "17_survival_analysis",
        "title": "Survival Analysis",
        "topics": {"16"},
        "purpose": "Censoring, Kaplan-Meier curves, log-rank tests, Cox regression, and hazard ratios.",
    },
    {
        "id": "18",
        "folder": "18_missing_data",
        "title": "Missing Data",
        "topics": {"17"},
        "purpose": "Missingness mechanisms, complete-case analysis, imputation, and sensitivity checks.",
    },
    {
        "id": "19",
        "folder": "19_clinical_prediction_models",
        "title": "Clinical Prediction Models",
        "topics": {"18", "19"},
        "purpose": "Risk prediction, screening, classification, clinical model performance, and related machine-learning material.",
    },
    {
        "id": "20",
        "folder": "20_sample_size_and_power",
        "title": "Sample Size and Power",
        "topics": {"26"},
        "purpose": "Sample size, power, clinical-trial planning, and pragmatic limitations of design calculations.",
    },
    {
        "id": "21",
        "folder": "21_causal_inference_basics",
        "title": "Causal Inference Basics",
        "topics": {"21"},
        "purpose": "Confounding, interaction, causal effect thinking, and introductory causal methods.",
    },
    {
        "id": "22",
        "folder": "22_meta_analysis_and_evidence_synthesis",
        "title": "Meta-analysis and Evidence Synthesis",
        "topics": {"22"},
        "purpose": "Evidence synthesis, fixed and random effects, heterogeneity, and forest-plot-oriented interpretation.",
    },
    {
        "id": "23",
        "folder": "23_reporting_interpretation_and_common_pitfalls",
        "title": "Reporting, Interpretation, and Common Pitfalls",
        "topics": {"23", "25"},
        "purpose": "Ethics, reporting, reproducible tables, interpretation, appraisal, and communication of uncertainty.",
    },
]


CONCEPT_RULES = [
    ("Kaplan-Meier curves", ("kaplan", "life tables")),
    ("Cox regression", ("cox",)),
    ("Survival outcomes", ("survival", "time-to-event", "hazard", "censoring")),
    ("Logistic regression", ("logistic", "ordinal logistic", "polytomous logistic")),
    ("Odds ratios", ("odds ratio", "odds ratios")),
    (
        "Linear regression",
        (
            "linear regression",
            "linear model",
            "linear models",
            "least squares",
            "multiple regression",
        ),
    ),
    ("Generalized linear models", ("generalized linear", "generalised linear", "glm")),
    ("Poisson and count models", ("poisson", "negative binomial", "count")),
    ("ANOVA", ("anova", "analysis of variance")),
    (
        "One- and two-sample tests",
        ("one-sample", "one sample", "two-sample", "two sample", "paired"),
    ),
    ("Nonparametric tests", ("nonparametric", "non-parametric", "rank", "wilcoxon", "kruskal")),
    ("Hypothesis testing", ("hypothesis", "significance", "p-value", "p value", "permutation")),
    ("Power", ("power",)),
    (
        "Confidence intervals",
        ("confidence interval", "confidence intervals", "interval estimation"),
    ),
    ("Estimation", ("estimation", "maximum likelihood", "sufficiency")),
    ("Probability foundations", ("probability", "conditional probability", "bayes")),
    (
        "Probability distributions",
        ("distribution", "distributions", "random variable", "binomial", "normal"),
    ),
    ("Sampling distributions", ("sampling distribution", "sampling distributions")),
    ("Resampling", ("bootstrap", "jackknife", "resampling")),
    (
        "Descriptive summaries",
        ("descriptive", "summary", "summarizing", "summarising", "central tendency", "dispersion"),
    ),
    (
        "Data visualization",
        ("visualization", "visualisation", "graph", "plot", "scatter", "graphics"),
    ),
    ("Categorical data", ("categorical", "contingency", "chi-square", "chi square", "proportions")),
    ("Correlation and association", ("correlation", "association", "relationship")),
    (
        "Study design",
        ("study design", "cohort", "case-control", "cross-sectional", "survey", "surveys"),
    ),
    ("Clinical trials", ("clinical trial", "clinical trials", "intervention studies")),
    ("Sample size", ("sample size", "recalculation")),
    ("Diagnostic testing", ("diagnostic", "screening", "sensitivity", "specificity")),
    ("Risk prediction", ("prediction", "risk classification", "classification")),
    (
        "Machine learning",
        ("machine learning", "recursive partitioning", "clustering", "cluster analysis"),
    ),
    ("Missing data", ("missing data", "imputation")),
    ("Causal inference", ("causal", "confounding", "interaction", "propensity")),
    (
        "Meta-analysis",
        ("meta-analysis", "meta analysis", "systematic review", "forest plot", "heterogeneity"),
    ),
    (
        "R programming",
        (
            "introduction to r",
            "r environment",
            "r fundamentals",
            "programming",
            "functions",
            "packages",
        ),
    ),
    ("R data structures", ("vectors", "arrays", "matrices", "data frames", "tabular data")),
    (
        "Data management",
        (
            "data management",
            "databases",
            "large datasets",
            "reading and writing files",
            "data handling",
        ),
    ),
    ("Reproducible reporting", ("documentation", "manuscript", "report", "reproducible")),
    (
        "Ethics and interpretation",
        ("ethics", "interpretation", "critical appraisal", "quality of life"),
    ),
    (
        "Multivariate analysis",
        ("multivariate", "principal component", "pca", "multidimensional scaling"),
    ),
    (
        "Simulation and numerical methods",
        ("monte carlo", "mcmc", "simulation", "optimization", "numerical"),
    ),
]


TOPIC_DEFAULT_CONCEPTS = {
    "01": "biostatistical reasoning; populations and samples; health-data questions",
    "02": "study design; data types; bias and measurement",
    "03": "descriptive summaries; distribution shape; exploratory description",
    "04": "data visualization; exploratory plots; statistical graphics",
    "05": "probability foundations; conditional probability; risk and odds",
    "06": "random variables; probability distributions; distribution families",
    "07": "sampling variability; sampling distributions; resampling",
    "08": "estimation; confidence intervals; precision",
    "09": "hypothesis testing; p-values; error rates",
    "10": "group comparison; mean differences; ANOVA",
    "11": "categorical data; proportions; odds and risk ratios",
    "12": "correlation; association; bivariate relationships",
    "13": "linear regression; adjustment; model diagnostics",
    "14": "logistic regression; odds ratios; binary outcomes",
    "15": "generalized linear models; count/rate outcomes; link functions",
    "16": "survival analysis; censoring; hazard ratios",
    "17": "missing data; imputation; sensitivity checks",
    "18": "diagnostic testing; screening; risk prediction",
    "19": "machine learning; classification; clustering",
    "21": "confounding; interaction; causal effect thinking",
    "22": "meta-analysis; heterogeneity; forest plots",
    "23": "reproducible reporting; documentation; manuscript tables",
    "24": "R programming; packages; data structures",
    "25": "ethics; reporting; interpretation",
    "26": "sample size; power; clinical-trial planning",
    "27": "multivariate analysis; dimension reduction; PCA",
    "28": "nonparametric tests; rank methods; distribution-free inference",
    "29": "simulation; numerical methods; computational statistics",
    "30": "data management; databases; large datasets",
}


def read_assignments() -> list[dict[str, str]]:
    with ASSIGNMENTS.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def symlink(src: Path, dst: Path) -> None:
    rel = os.path.relpath(src, dst.parent)
    if dst.exists() or dst.is_symlink():
        if dst.is_symlink() and os.readlink(dst) == rel:
            return
        raise FileExistsError(f"Refusing to overwrite existing file: {dst}")
    dst.symlink_to(rel)


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def md_escape(value: str) -> str:
    return (value or "").replace("|", "\\|").replace("\n", " ")


def normalize(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[_:/(),.;-]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def infer_concepts(row: dict[str, str]) -> str:
    text = normalize(
        " ".join(
            [
                row.get("chapter_title", ""),
                row.get("source_topic_name", ""),
                Path(row.get("original_chapter_file", "")).stem,
            ]
        )
    )
    concepts: list[str] = []
    for concept, keywords in CONCEPT_RULES:
        if any(normalize(keyword) in text for keyword in keywords):
            concepts.append(concept)
    if not concepts:
        return TOPIC_DEFAULT_CONCEPTS.get(row.get("topic_id", ""), "manual review needed")
    return "; ".join(concepts[:5])


def main() -> None:
    rows = read_assignments()
    by_topic: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        by_topic[row["topic_id"]].append(row)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    material_rows: list[dict[str, str]] = []
    chapter_index_rows: list[dict[str, str]] = []

    for chapter in CHAPTERS:
        folder = OUT_DIR / chapter["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        selected = []
        for topic_id in chapter["topics"]:
            selected.extend(by_topic.get(topic_id, []))
        selected.sort(
            key=lambda r: (r["topic_id"], r["source_book_id"], r["original_chapter_file"])
        )

        for row in selected:
            src = ROOT / row["original_chapter_file"]
            grouped_name = f"{row['source_book_id']}__{Path(row['original_chapter_file']).name}"
            dst = folder / grouped_name
            symlink(src, dst)
            concepts = infer_concepts(row)
            material_rows.append(
                {
                    "book_chapter_id": chapter["id"],
                    "book_chapter_title": chapter["title"],
                    "book_chapter_folder": chapter["folder"],
                    "source_topic_id": row["topic_id"],
                    "source_topic_name": row["topic_name"],
                    "source_book_id": row["source_book_id"],
                    "chapter_title": row["chapter_title"],
                    "concepts_treated": concepts,
                    "original_chapter_file": row["original_chapter_file"],
                    "book_chapter_material_path": str(dst.relative_to(ROOT)),
                    "confidence": row["confidence"],
                    "notes": row["notes"],
                }
            )

        chapter_index_rows.append(
            {
                "book_chapter_id": chapter["id"],
                "book_chapter_title": chapter["title"],
                "book_chapter_folder": chapter["folder"],
                "source_topic_ids": ";".join(sorted(chapter["topics"])),
                "number_of_materials": str(len(selected)),
                "purpose": chapter["purpose"],
            }
        )

        table_rows = [
            f"| {md_escape(row['source_book_id'])} | {md_escape(row['chapter_title'])} | "
            f"{md_escape(infer_concepts(row))} | "
            f"{row['topic_id']} {md_escape(row['topic_name'])} | {row['confidence']} | "
            f"{md_escape(row['notes'])} |"
            for row in selected
        ]
        low = [row for row in selected if row["confidence"] in {"low", "uncertain"}]
        manual = "No low-confidence material in this chapter folder."
        if low:
            manual = "\n".join(
                f"- {row['source_book_id']} / {Path(row['original_chapter_file']).name}: {row['notes']}"
                for row in low
            )

        readme = [
            f"# Chapter {chapter['id']}: {chapter['title']}",
            "",
            "## Purpose",
            "",
            chapter["purpose"],
            "",
            "## Source topic groups used",
            "",
            *[f"- {topic_id}" for topic_id in sorted(chapter["topics"])],
            "",
            "## Included reference materials",
            "",
            "| Source book | Detected title | Concepts treated | Source topic | Confidence | Notes |",
            "|---|---|---|---|---|---|",
            *table_rows,
            "",
            "## Manual review notes",
            "",
            manual,
            "",
        ]
        (folder / "README.md").write_text("\n".join(readme), encoding="utf-8")

    write_csv(
        INDEX_DIR / "book_chapters_index.csv",
        chapter_index_rows,
        [
            "book_chapter_id",
            "book_chapter_title",
            "book_chapter_folder",
            "source_topic_ids",
            "number_of_materials",
            "purpose",
        ],
    )
    write_csv(
        INDEX_DIR / "book_chapter_materials_index.csv",
        material_rows,
        [
            "book_chapter_id",
            "book_chapter_title",
            "book_chapter_folder",
            "source_topic_id",
            "source_topic_name",
            "source_book_id",
            "chapter_title",
            "concepts_treated",
            "original_chapter_file",
            "book_chapter_material_path",
            "confidence",
            "notes",
        ],
    )

    summary = [
        "# Applied Biostatistics Book Chapter Materials",
        "",
        "This folder organizes existing chapter-level PDF references into a proposed applied biostatistics book outline.",
        "",
        "The PDF files in chapter folders are relative symlinks to the original split chapters. No source PDFs were modified.",
        "",
        "## Chapters",
        "",
        "| # | Chapter | Materials |",
        "|---|---|---:|",
        *[
            f"| {row['book_chapter_id']} | {md_escape(row['book_chapter_title'])} | {row['number_of_materials']} |"
            for row in chapter_index_rows
        ],
        "",
        "## Index files",
        "",
        "- `00_index/book_chapters_index.csv`",
        "- `00_index/book_chapter_materials_index.csv`",
        "",
    ]
    (OUT_DIR / "README.md").write_text("\n".join(summary), encoding="utf-8")

    print(f"chapters={len(CHAPTERS)} materials={len(material_rows)} output={OUT_DIR.name}")


if __name__ == "__main__":
    main()
