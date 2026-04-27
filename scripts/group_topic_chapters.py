#!/usr/bin/env python3
"""Regroup split book chapter PDFs into conservative topic folders.

This script creates symlinks only; it never edits source PDFs.
"""

from __future__ import annotations

import csv
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BOOKS_DIR = ROOT / "books-split"
MAPS_DIR = ROOT / "chapter_maps"
OUT_DIR = ROOT / "topic_grouped_chapters"
INDEX_DIR = OUT_DIR / "00_index"


@dataclass(frozen=True)
class Topic:
    topic_id: str
    name: str
    folder: str
    keywords: tuple[str, ...]
    purpose: str
    subtopics: tuple[str, ...]


TOPICS: tuple[Topic, ...] = (
    Topic(
        "01",
        "Introduction to Biostatistics",
        "01_introduction_to_biostatistics",
        (
            "introduction to biostatistics",
            "scientific method",
            "mostly about statistics",
            "health statistics",
            "medical statistics",
            "general overview",
            "basic concepts",
            "basics",
            "introduction and overview",
        ),
        "introductory biostatistics, scientific reasoning, and orientation chapters.",
        ("Biostatistical reasoning", "Scientific method", "Health data context"),
    ),
    Topic(
        "02",
        "Study Design and Data Types",
        "02_study_design_and_data_types",
        (
            "study design",
            "data types",
            "epidemiology",
            "case-control",
            "cohort",
            "cross-sectional",
            "clinical trials",
            "experimental design",
            "observational",
            "surveys",
            "standardisation",
        ),
        "study designs, epidemiologic designs, and data-type foundations.",
        ("Study designs", "Epidemiologic designs", "Data structures", "Measurement types"),
    ),
    Topic(
        "03",
        "Descriptive Statistics",
        "03_descriptive_statistics",
        (
            "descriptive statistics",
            "summary statistics",
            "summarizing data",
            "summarising data",
            "data description",
            "simple data exploration",
            "data exploration",
            "central tendency",
            "dispersion",
            "univariate statistical analysis",
            "organizing and displaying data",
            "elementary statistics",
        ),
        "descriptive statistics, numerical summaries, and exploratory description of data.",
        (
            "Central tendency",
            "Dispersion",
            "Distribution shape",
            "Outliers",
            "Exploratory summaries",
        ),
    ),
    Topic(
        "04",
        "Data Visualization",
        "04_data_visualization",
        (
            "visualization",
            "visualisation",
            "graphical display",
            "graphical displays",
            "graphics",
            "advanced graphics",
            "scatter plots",
            "plotting",
            "tables and graphs",
            "plot customization",
            "interactive 3d plots",
        ),
        "visual and graphical display of data.",
        (
            "Statistical graphics",
            "Exploratory plots",
            "Multivariate visualization",
            "Tables and graphs",
        ),
    ),
    Topic(
        "05",
        "Probability Foundations",
        "05_probability_foundations",
        (
            "introduction to probability",
            "probability",
            "probability theory",
            "a little bit of probability",
            "conditional probability",
            "bayes theorem",
        ),
        "probability foundations before distribution-specific material.",
        ("Probability rules", "Conditional probability", "Random events", "Bayes theorem"),
    ),
    Topic(
        "06",
        "Probability Distributions",
        "06_probability_distributions",
        (
            "probability distribution",
            "probability distributions",
            "random variable",
            "random variables",
            "discrete distributions",
            "continuous probability distributions",
            "univariate distributions",
            "multivariate distributions",
            "statistical distributions",
            "frequency distributions",
            "special distributions",
            "limiting distributions",
            "binomial",
            "poisson",
            "normal distribution",
        ),
        "probability distributions, random variables, and common distribution families.",
        (
            "Random variables",
            "Discrete distributions",
            "Continuous distributions",
            "Distribution families",
        ),
    ),
    Topic(
        "07",
        "Sampling and Sampling Distributions",
        "07_sampling_and_sampling_distributions",
        (
            "sampling distribution",
            "sampling distributions",
            "sampling",
            "sample survey",
            "survey sampling",
            "resampling",
            "bootstrap",
            "jackknife",
        ),
        "sampling concepts, sampling distributions, and resampling foundations.",
        ("Sampling distributions", "Sampling methods", "Bootstrap", "Jackknife", "Resampling"),
    ),
    Topic(
        "08",
        "Estimation and Confidence Intervals",
        "08_estimation_and_confidence_intervals",
        (
            "estimation",
            "confidence interval",
            "confidence intervals",
            "interval estimation",
            "point estimation",
            "maximum likelihood",
            "sufficiency",
        ),
        "estimation, interval estimation, and confidence interval chapters.",
        ("Point estimation", "Interval estimation", "Confidence intervals", "Precision"),
    ),
    Topic(
        "09",
        "Hypothesis Testing",
        "09_hypothesis_testing",
        (
            "hypothesis testing",
            "hypothesis test",
            "tests of hypothesis",
            "significance",
            "p-value",
            "p value",
            "power",
            "type i error",
            "goodness-of-fit",
            "goodness of fit",
            "permutation tests",
            "conditional inference",
            "simple inference",
            "simultaneous inference",
            "statistical inference",
            "statistical inferences",
            "methods of statistical inference",
        ),
        "general hypothesis testing and inference chapters.",
        ("Null hypotheses", "P-values", "Power", "Error rates", "Goodness-of-fit"),
    ),
    Topic(
        "10",
        "Comparing Means",
        "10_comparing_means",
        (
            "two-sample",
            "two sample",
            "one-sample",
            "one sample",
            "comparing means",
            "t-test",
            "anova",
            "analysis of variance",
            "k-sample",
            "paired",
            "multiple comparisons",
            "multisample inference",
        ),
        "one-sample, two-sample, k-sample, ANOVA, and mean-comparison methods.",
        ("One-sample tests", "Two-sample tests", "ANOVA", "Multiple comparisons", "Paired designs"),
    ),
    Topic(
        "11",
        "Comparing Proportions",
        "11_comparing_proportions",
        (
            "categorical data",
            "categorical variables",
            "proportions",
            "contingency",
            "chi-square",
            "chi square",
            "risk ratio",
            "odds ratios",
            "odds ratio",
            "matched case-control",
        ),
        "comparisons involving proportions, categorical outcomes, and contingency tables.",
        ("Proportions", "Contingency tables", "Odds ratios", "Risk ratios", "Categorical tests"),
    ),
    Topic(
        "12",
        "Correlation and Association",
        "12_correlation_and_association",
        ("correlation", "association", "scatter", "relationship"),
        "correlation, association, and simple bivariate relationships.",
        ("Correlation", "Association", "Bivariate relationships", "Scatterplots"),
    ),
    Topic(
        "13",
        "Linear Regression",
        "13_linear_regression",
        (
            "linear regression",
            "multiple linear regression",
            "multiple regression",
            "linear model",
            "linear models",
            "stratified linear regression",
            "curvilinear relationship",
            "least squares",
            "regression analysis",
            "regression models",
            "fitting regression",
            "multivariable modeling",
            "regression data reduction",
            "continuous y",
            "transform both sides regression",
            "nonlinear curve fitting",
        ),
        "linear regression and linear model chapters.",
        (
            "Simple regression",
            "Multiple regression",
            "Model coefficients",
            "Linear model assumptions",
        ),
    ),
    Topic(
        "14",
        "Logistic Regression",
        "14_logistic_regression",
        ("logistic regression", "ordinal logistic", "polytomous logistic", "multinomial logistic"),
        "binary, ordinal, and multinomial logistic regression chapters.",
        (
            "Binary logistic regression",
            "Ordinal logistic regression",
            "Multinomial logistic regression",
            "Odds ratios",
        ),
    ),
    Topic(
        "15",
        "Generalized Linear Models",
        "15_generalized_linear_models",
        (
            "generalized linear",
            "generalised linear",
            "glm",
            "poisson",
            "negative binomial",
            "generalised additive",
            "generalized additive",
            "estimating equations",
        ),
        "generalized linear, count, additive, and related model families.",
        (
            "GLMs",
            "Poisson regression",
            "Negative binomial regression",
            "Generalized additive models",
        ),
    ),
    Topic(
        "16",
        "Survival Analysis",
        "16_survival_analysis",
        ("survival", "cox", "kaplan", "hazard", "censoring", "time-to-event", "life tables"),
        "survival analysis, Cox regression, life tables, and time-to-event methods.",
        ("Censoring", "Kaplan-Meier", "Cox regression", "Hazards", "Life tables"),
    ),
    Topic(
        "17",
        "Missing Data",
        "17_missing_data",
        (
            "missing data",
            "imputation",
            "multiple imputation",
            "complete case",
            "mcar",
            "mar",
            "mnar",
        ),
        "missing data concepts and imputation methods.",
        ("Missingness mechanisms", "Complete-case analysis", "Imputation", "Multiple imputation"),
    ),
    Topic(
        "18",
        "Clinical Prediction Models",
        "18_clinical_prediction_models",
        (
            "prediction",
            "risk prediction",
            "risk classification",
            "diagnostic testing",
            "screening",
            "classification",
            "predicting",
        ),
        "diagnostic testing, screening, risk prediction, and clinical prediction models.",
        ("Screening", "Diagnostic testing", "Risk prediction", "Classification"),
    ),
    Topic(
        "19",
        "Machine Learning",
        "19_machine_learning",
        (
            "machine learning",
            "recursive partitioning",
            "classification trees",
            "random forest",
            "support vector",
            "neural network",
            "cluster analysis",
            "clustering",
        ),
        "machine learning and algorithmic prediction chapters.",
        ("Tree methods", "Classification", "Clustering", "Algorithmic prediction"),
    ),
    Topic(
        "20",
        "Model Validation and Calibration",
        "20_model_validation_and_calibration",
        (
            "validation",
            "calibration",
            "overfitting",
            "model performance",
            "bootstrapping validation",
        ),
        "model validation, calibration, and performance assessment.",
        ("Internal validation", "Calibration", "Discrimination", "Overfitting"),
    ),
    Topic(
        "21",
        "Causal Inference",
        "21_causal_inference",
        (
            "causal",
            "confounding",
            "interaction",
            "propensity",
            "instrumental variable",
            "counterfactual",
        ),
        "causal inference, confounding, and effect-estimation chapters.",
        ("Confounding", "Interaction", "Causal effects", "Propensity methods"),
    ),
    Topic(
        "22",
        "Meta Analysis",
        "22_meta_analysis",
        (
            "meta-analysis",
            "meta analysis",
            "systematic review",
            "forest plot",
            "heterogeneity",
            "random effects",
            "fixed effects",
        ),
        "meta-analysis and systematic evidence synthesis chapters.",
        ("Forest plots", "Heterogeneity", "Fixed effects", "Random effects", "Publication bias"),
    ),
    Topic(
        "23",
        "Reproducible Research with R",
        "23_reproducible_research_with_r",
        (
            "documentation",
            "reproducible",
            "manuscript",
            "table stacking",
            "report",
            "r markdown",
            "markdown",
        ),
        "reproducible reporting, documentation, and manuscript-oriented workflows.",
        ("Documentation", "Manuscript tables", "Reporting workflows", "Reproducibility"),
    ),
    Topic(
        "24",
        "R Programming and Workflows",
        "24_r_programming_and_workflows",
        (
            "introduction to r",
            "basics of r",
            "starting to use r",
            "r environment",
            "r fundamentals",
            "getting started",
            "programming",
            "r packages",
            "functions",
            "vectors",
            "arrays",
            "matrices",
            "data frames",
            "software for data analysis",
            "epicalc functions",
            "date and time",
            "random numbers in r",
            "reading and writing files",
            "conditions and loops",
            "exceptions timings and visibility",
            "r software",
        ),
        "R programming, packages, data objects, and software workflows.",
        ("R basics", "Data objects", "Functions", "Packages", "Programming workflows"),
    ),
    Topic(
        "25",
        "Ethics Reporting and Interpretation",
        "25_ethics_reporting_and_interpretation",
        (
            "ethics",
            "reporting",
            "interpretation",
            "critical appraisal",
            "research ethics",
            "quality of life",
        ),
        "ethics, reporting, interpretation, and critical appraisal chapters.",
        ("Research ethics", "Critical appraisal", "Interpretation", "Reporting"),
    ),
    Topic(
        "26",
        "Clinical Trials and Sample Size",
        "26_clinical_trials_and_sample_size",
        (
            "clinical trial",
            "clinical trials",
            "sample size",
            "power calculation",
            "recalculation",
            "drug development",
            "real-world evidence",
            "intervention studies",
        ),
        "clinical trial methods, sample size, power calculation, and real-world evidence chapters.",
        ("Trial design", "Sample size", "Power", "Drug development", "Real-world evidence"),
    ),
    Topic(
        "27",
        "Multivariate and Dimension Reduction",
        "27_multivariate_and_dimension_reduction",
        (
            "multivariate",
            "principal component",
            "pca",
            "factor analysis",
            "discriminant",
            "canonical",
            "multidimensional scaling",
        ),
        "multivariate analysis and dimension-reduction methods.",
        ("Multivariate analysis", "PCA", "Dimension reduction", "Scaling methods"),
    ),
    Topic(
        "28",
        "Nonparametric Methods",
        "28_nonparametric_methods",
        ("nonparametric", "non-parametric", "rank", "wilcoxon", "kruskal", "distribution-free"),
        "nonparametric and rank-based statistical methods.",
        ("Rank methods", "Distribution-free tests", "Nonparametric inference"),
    ),
    Topic(
        "29",
        "Bayesian and Simulation Methods",
        "29_bayesian_and_simulation_methods",
        (
            "bayesian",
            "monte carlo",
            "mcmc",
            "simulation",
            "generating random",
            "markov chain",
            "numerical methods",
            "optimization",
            "numerical techniques",
            "computational statistics",
        ),
        "Bayesian, simulation, Monte Carlo, numerical, and computational methods.",
        ("Monte Carlo", "MCMC", "Simulation", "Optimization", "Numerical methods"),
    ),
    Topic(
        "30",
        "Data Management and Databases",
        "30_data_management_and_databases",
        (
            "database",
            "databases",
            "data management",
            "large datasets",
            "data frames",
            "data wrangling",
            "tabular data",
            "advanced data handling",
        ),
        "data management, databases, and dataset handling.",
        ("Databases", "Data management", "Large datasets", "Data frames"),
    ),
)

UNCERTAIN = Topic(
    "zz",
    "Uncertain or Mixed",
    "zz_uncertain_or_mixed",
    ("uncertain", "mixed"),
    "chapters whose topic is administrative, mixed, or insufficiently clear from metadata.",
    ("Front matter", "Indexes", "Appendices", "References", "Mixed or ambiguous chapters"),
)

ADMIN_PATTERNS = (
    "front matter",
    "index",
    "bibliography",
    "references",
    "appendix",
    "answers",
    "notation",
    "postscript",
    "preface",
    "contents",
    "tables of distributions",
    "proofs of selected",
    "critical values",
    "guide to hypothesis testing",
    "back cover",
    "reference list",
    "about the author",
    "glossary",
)

PRIORITY = {
    "14": 130,
    "16": 130,
    "17": 130,
    "22": 130,
    "26": 128,
    "15": 125,
    "13": 124,
    "11": 122,
    "10": 121,
    "28": 120,
    "18": 118,
    "19": 116,
    "27": 114,
    "29": 112,
    "30": 110,
    "08": 105,
    "09": 104,
    "06": 103,
    "05": 102,
    "07": 101,
    "04": 100,
    "03": 99,
    "24": 98,
    "21": 97,
    "25": 96,
    "02": 95,
    "01": 90,
}


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[_:/(),.;-]+", " ", text)
    text = re.sub(r"\\bchapter\\b\\s*\\d*", " ", text)
    text = re.sub(r"\\b\\d+\\b", " ", text)
    return re.sub(r"\\s+", " ", text).strip()


def title_from_filename(path: Path) -> str:
    stem = re.sub(r"^\\d+[-_ ]*", "", path.stem)
    return stem.replace("-", " ").replace("_", " ").strip()


def read_maps() -> dict[tuple[str, str], dict[str, str]]:
    rows: dict[tuple[str, str], dict[str, str]] = {}
    for path in sorted(MAPS_DIR.glob("*_chapter_map.csv")):
        with path.open(newline="", encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                rows[(row.get("book", ""), row.get("chapter_number", ""))] = row
    return rows


def chapter_number(path: Path) -> str:
    match = re.match(r"^(\\d+)", path.name)
    return match.group(1) if match else ""


def score_topic(topic: Topic, text: str) -> int:
    score = 0
    for keyword in topic.keywords:
        kw = normalize(keyword)
        if not kw:
            continue
        if kw in text:
            score += max(3, len(kw.split()) * 3)
        elif all(part in text for part in kw.split()):
            score += len(kw.split())
    return score


def classify(book_id: str, chapter_title: str, file_title: str) -> tuple[Topic, str, str, str]:
    combined = normalize(" ".join([chapter_title, file_title, book_id]))
    title_only = normalize(" ".join([chapter_title, file_title]))

    if any(pattern in title_only for pattern in ADMIN_PATTERNS):
        return UNCERTAIN, "manual_heuristic", "uncertain", "administrative or reference material"

    scores = [
        (score_topic(topic, combined), PRIORITY.get(topic.topic_id, 0), topic) for topic in TOPICS
    ]
    scores.sort(reverse=True, key=lambda item: (item[0], item[1]))
    best_score, _, best = scores[0]
    second_score = scores[1][0] if len(scores) > 1 else 0

    if best_score == 0:
        return (
            UNCERTAIN,
            "manual_heuristic",
            "uncertain",
            "no strong topic keywords in title or filename",
        )

    method = "index_title" if chapter_title else "filename"
    if best_score >= 9 and best_score >= second_score + 3:
        confidence = "high"
    elif best_score >= 6 and best_score >= second_score:
        confidence = "medium"
    else:
        confidence = "low"

    note = f"matched topic keywords from {'chapter map title' if chapter_title else 'filename'}"
    if second_score and best_score - second_score < 3:
        note += "; adjacent topic overlap, manual check suggested"
        if confidence == "high":
            confidence = "medium"
    return best, method, confidence, note


def ensure_link(src: Path, dst: Path) -> str:
    rel_src = os.path.relpath(src, dst.parent)
    if dst.exists() or dst.is_symlink():
        if dst.is_symlink() and os.readlink(dst) == rel_src:
            return "symlink"
        raise FileExistsError(f"Refusing to overwrite existing grouped file: {dst}")
    dst.symlink_to(rel_src)
    return "symlink"


def csv_write(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def md_table_value(value: str) -> str:
    return (value or "").replace("|", "\\|").replace("\n", " ")


def write_readme(topic: Topic, assignments: list[dict[str, str]]) -> None:
    folder = OUT_DIR / topic.folder
    rows = []
    for item in sorted(
        assignments, key=lambda r: (r["source_book_id"], r["original_chapter_file"])
    ):
        rows.append(
            f"| {md_table_value(item['source_book_id'])} | {md_table_value(Path(item['grouped_file_path']).name)} | "
            f"{md_table_value(item['chapter_title'])} | {item['confidence']} | {md_table_value(item['notes'])} |"
        )
    manual_notes = [a for a in assignments if a["confidence"] in {"low", "uncertain"}]
    manual_text = "No specific low-confidence assignment in this folder."
    if manual_notes:
        manual_text = "\n".join(
            f"- {a['source_book_id']} / {a['original_chapter_file']}: {a['notes']}"
            for a in manual_notes
        )

    content = [
        f"# Topic: {topic.name}",
        "",
        "## Purpose",
        "",
        f"This folder regroups chapters dealing with {topic.purpose}",
        "",
        "## Included chapters",
        "",
        "| Source book | Chapter file | Detected title | Confidence | Notes |",
        "|---|---|---|---|---|",
        *rows,
        "",
        "## Common subtopics detected",
        "",
        *[f"- {subtopic}" for subtopic in topic.subtopics],
        "",
        "## Manual review notes",
        "",
        manual_text,
        "",
    ]
    (folder / "README.md").write_text("\n".join(content), encoding="utf-8")


def main() -> None:
    maps = read_maps()
    pdfs = sorted(BOOKS_DIR.glob("*/*.pdf"))
    if not pdfs:
        raise SystemExit("No source PDFs found.")

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    assignments: list[dict[str, str]] = []
    by_topic: dict[str, list[dict[str, str]]] = defaultdict(list)
    link_mode = "symlink"

    for idx, src in enumerate(pdfs, start=1):
        book_id = src.parent.name
        number = chapter_number(src)
        meta = maps.get((book_id, number), {})
        chapter_title = meta.get("chapter_title", "") or title_from_filename(src)
        topic, method, confidence, note = classify(book_id, chapter_title, title_from_filename(src))
        folder = OUT_DIR / topic.folder
        folder.mkdir(parents=True, exist_ok=True)
        grouped_name = f"{book_id}__{src.name}"
        grouped_path = folder / grouped_name
        try:
            link_mode = ensure_link(src, grouped_path)
        except OSError:
            # Symlink fallback. This is intentionally rare and documented in the report.
            if grouped_path.exists():
                raise
            import shutil

            shutil.copy2(src, grouped_path)
            link_mode = "copy"

        row = {
            "assignment_id": f"A{idx:04d}",
            "source_book_id": book_id,
            "source_title": book_id.replace("-", " "),
            "chapter_title": chapter_title,
            "original_chapter_file": str(src.relative_to(ROOT)),
            "topic_id": topic.topic_id,
            "topic_name": topic.name,
            "grouped_file_path": str(grouped_path.relative_to(ROOT)),
            "assignment_method": method,
            "confidence": confidence,
            "notes": note,
        }
        assignments.append(row)
        by_topic[topic.folder].append(row)

    topic_lookup = {topic.folder: topic for topic in TOPICS}
    topic_lookup[UNCERTAIN.folder] = UNCERTAIN
    for folder, items in by_topic.items():
        write_readme(topic_lookup[folder], items)

    topic_rows = []
    for folder in sorted(by_topic):
        topic = topic_lookup[folder]
        topic_rows.append(
            {
                "topic_id": topic.topic_id,
                "topic_name": topic.name,
                "topic_folder": topic.folder,
                "number_of_chapters": str(len(by_topic[folder])),
                "main_keywords": "; ".join(topic.keywords[:10]),
                "notes": "non-empty group created from chapter map titles and filenames",
            }
        )

    csv_write(
        INDEX_DIR / "topic_groups_index.csv",
        topic_rows,
        ["topic_id", "topic_name", "topic_folder", "number_of_chapters", "main_keywords", "notes"],
    )
    csv_write(
        INDEX_DIR / "chapter_topic_assignments.csv",
        assignments,
        [
            "assignment_id",
            "source_book_id",
            "source_title",
            "chapter_title",
            "original_chapter_file",
            "topic_id",
            "topic_name",
            "grouped_file_path",
            "assignment_method",
            "confidence",
            "notes",
        ],
    )

    confidence_counts = Counter(a["confidence"] for a in assignments)
    uncertain = [a for a in assignments if a["topic_id"] == "zz"]
    duplicate_basenames = defaultdict(list)
    for a in assignments:
        duplicate_basenames[Path(a["original_chapter_file"]).name].append(a)
    duplicate_lines = []
    for basename, items in sorted(duplicate_basenames.items()):
        if len(items) > 1:
            books = ", ".join(sorted(i["source_book_id"] for i in items)[:8])
            duplicate_lines.append(
                f"- `{basename}` appears in {len(items)} source folders: {books}"
            )
    if not duplicate_lines:
        duplicate_lines = ["- No repeated grouped filenames after adding source book prefixes."]

    manual_groups = sorted(
        (folder, items)
        for folder, items in by_topic.items()
        if folder == UNCERTAIN.folder or any(i["confidence"] in {"low", "uncertain"} for i in items)
    )
    manual_lines = [
        f"- `{folder}`: {len(items)} chapter(s), includes uncertain or low-confidence assignments"
        for folder, items in manual_groups
    ] or ["- No topic group has low-confidence assignments."]

    report = [
        "# Grouping Report",
        "",
        "## Summary",
        "",
        f"- Number of chapter PDFs inspected: {len(pdfs)}",
        f"- Number of topic groups created: {len(by_topic)}",
        f"- Number of chapters assigned with high confidence: {confidence_counts.get('high', 0)}",
        f"- Number of chapters assigned with medium confidence: {confidence_counts.get('medium', 0)}",
        f"- Number of chapters assigned with low confidence: {confidence_counts.get('low', 0)}",
        f"- Number of chapters left uncertain: {confidence_counts.get('uncertain', 0)}",
        f"- Grouped file mode: {link_mode}s",
        "",
        "## Topic groups created",
        "",
        *[
            f"- `{topic_lookup[folder].folder}`: {len(items)} chapter(s)"
            for folder, items in sorted(by_topic.items())
        ],
        "",
        "## Uncertain chapters",
        "",
        *([f"- `{a['original_chapter_file']}`: {a['notes']}" for a in uncertain] or ["- None."]),
        "",
        "## Possible duplicate chapters",
        "",
        *duplicate_lines[:100],
        "",
        "## Suggested manual checks",
        "",
        *manual_lines,
        "",
        "## Suggested next step",
        "",
        "After manually validating the groups, the next step is to create a chapter blueprint for each topic using the grouped references.",
        "",
    ]
    (INDEX_DIR / "grouping_report.md").write_text("\n".join(report), encoding="utf-8")

    print(
        f"inspected={len(pdfs)} groups={len(by_topic)} high={confidence_counts.get('high', 0)} "
        f"medium={confidence_counts.get('medium', 0)} low={confidence_counts.get('low', 0)} "
        f"uncertain={confidence_counts.get('uncertain', 0)} mode={link_mode}"
    )


if __name__ == "__main__":
    main()
