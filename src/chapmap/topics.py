"""Topic loading and chapter classification."""

from __future__ import annotations

from pathlib import Path

import yaml
from rapidfuzz import fuzz


DEFAULT_TOPICS = {
    "introduction_to_biostatistics": {
        "label": "Introduction to Biostatistics",
        "folder": "01_introduction_to_biostatistics",
        "keywords": [
            "introduction to biostatistics",
            "biostatistics",
            "medical statistics",
            "health statistics",
            "clinical data",
        ],
    },
    "study_design_and_data_types": {
        "label": "Study Design and Data Types",
        "folder": "02_study_design_and_data_types",
        "keywords": [
            "study design",
            "clinical trial",
            "cohort study",
            "case-control",
            "cross-sectional",
            "data types",
            "variables",
        ],
    },
    "descriptive_statistics": {
        "label": "Descriptive Statistics",
        "folder": "03_descriptive_statistics",
        "keywords": [
            "descriptive statistics",
            "summary statistics",
            "summarizing data",
            "data description",
            "central tendency",
            "variability",
            "dispersion",
            "mean",
            "median",
            "standard deviation",
            "quartile",
        ],
    },
    "data_visualization": {
        "label": "Data Visualization",
        "folder": "04_data_visualization",
        "keywords": [
            "data visualization",
            "graphs",
            "plots",
            "histogram",
            "boxplot",
            "scatterplot",
            "graphical display",
        ],
    },
    "probability_foundations": {
        "label": "Probability Foundations",
        "folder": "05_probability_foundations",
        "keywords": [
            "probability",
            "probability theory",
            "random experiment",
            "conditional probability",
            "bayes",
        ],
    },
    "probability_distributions": {
        "label": "Probability Distributions",
        "folder": "06_probability_distributions",
        "keywords": [
            "probability distribution",
            "random variable",
            "binomial",
            "poisson",
            "normal distribution",
            "gaussian",
            "exponential distribution",
            "density",
            "cumulative distribution",
        ],
    },
    "sampling_and_sampling_distributions": {
        "label": "Sampling and Sampling Distributions",
        "folder": "07_sampling_and_sampling_distributions",
        "keywords": [
            "sampling",
            "sampling distribution",
            "central limit theorem",
            "standard error",
            "sample size",
        ],
    },
    "estimation_and_confidence_intervals": {
        "label": "Estimation and Confidence Intervals",
        "folder": "08_estimation_and_confidence_intervals",
        "keywords": [
            "estimation",
            "estimator",
            "confidence interval",
            "interval estimation",
            "uncertainty",
        ],
    },
    "hypothesis_testing": {
        "label": "Hypothesis Testing",
        "folder": "09_hypothesis_testing",
        "keywords": [
            "hypothesis testing",
            "significance test",
            "p-value",
            "type i error",
            "type ii error",
            "power",
            "null hypothesis",
        ],
    },
    "comparing_means": {
        "label": "Comparing Means",
        "folder": "10_comparing_means",
        "keywords": [
            "t test",
            "comparing means",
            "analysis of variance",
            "anova",
            "paired test",
            "two-sample test",
        ],
    },
    "comparing_proportions": {
        "label": "Comparing Proportions",
        "folder": "11_comparing_proportions",
        "keywords": [
            "comparing proportions",
            "chi-square",
            "fisher exact",
            "contingency table",
            "risk difference",
            "relative risk",
        ],
    },
    "correlation_and_association": {
        "label": "Correlation and Association",
        "folder": "12_correlation_and_association",
        "keywords": ["correlation", "association", "covariance", "pearson", "spearman"],
    },
    "linear_regression": {
        "label": "Linear Regression",
        "folder": "13_linear_regression",
        "keywords": [
            "linear regression",
            "simple regression",
            "multiple regression",
            "least squares",
            "linear model",
        ],
    },
    "logistic_regression": {
        "label": "Logistic Regression",
        "folder": "14_logistic_regression",
        "keywords": ["logistic regression", "odds ratio", "binary outcome", "logit"],
    },
    "generalized_linear_models": {
        "label": "Generalized Linear Models",
        "folder": "15_generalized_linear_models",
        "keywords": ["generalized linear model", "glm", "poisson regression", "link function"],
    },
    "survival_analysis": {
        "label": "Survival Analysis",
        "folder": "16_survival_analysis",
        "keywords": [
            "survival analysis",
            "time-to-event",
            "censoring",
            "kaplan-meier",
            "cox regression",
            "hazard",
            "restricted mean survival time",
        ],
    },
    "missing_data": {
        "label": "Missing Data",
        "folder": "17_missing_data",
        "keywords": [
            "missing data",
            "imputation",
            "multiple imputation",
            "complete case",
            "mcar",
            "mar",
            "mnar",
        ],
    },
    "clinical_prediction_models": {
        "label": "Clinical Prediction Models",
        "folder": "18_clinical_prediction_models",
        "keywords": [
            "prediction model",
            "clinical prediction",
            "risk prediction",
            "prognostic model",
            "diagnostic model",
        ],
    },
    "machine_learning": {
        "label": "Machine Learning",
        "folder": "19_machine_learning",
        "keywords": [
            "machine learning",
            "random forest",
            "support vector machine",
            "neural network",
            "classification",
            "supervised learning",
        ],
    },
    "model_validation_and_calibration": {
        "label": "Model Validation and Calibration",
        "folder": "20_model_validation_and_calibration",
        "keywords": [
            "validation",
            "calibration",
            "discrimination",
            "cross-validation",
            "auc",
            "brier score",
            "external validation",
        ],
    },
    "causal_inference": {
        "label": "Causal Inference",
        "folder": "21_causal_inference",
        "keywords": [
            "causal inference",
            "treatment effect",
            "confounding",
            "propensity score",
            "instrumental variable",
            "directed acyclic graph",
        ],
    },
    "meta_analysis": {
        "label": "Meta-analysis",
        "folder": "22_meta_analysis",
        "keywords": [
            "meta-analysis",
            "systematic review",
            "forest plot",
            "heterogeneity",
            "fixed effect",
            "random effects",
            "publication bias",
        ],
    },
    "reproducible_research_with_r": {
        "label": "Reproducible Research with R",
        "folder": "23_reproducible_research_with_r",
        "keywords": ["reproducible research", "r markdown", "quarto", "workflow", "reporting"],
    },
    "r_programming_and_workflows": {
        "label": "R Programming and Workflows",
        "folder": "24_r_programming_and_workflows",
        "keywords": [
            "r programming",
            "tidyverse",
            "data wrangling",
            "script",
            "function",
            "package",
        ],
    },
    "ethics_reporting_and_interpretation": {
        "label": "Ethics, Reporting, and Interpretation",
        "folder": "25_ethics_reporting_and_interpretation",
        "keywords": [
            "ethics",
            "reporting",
            "interpretation",
            "reproducibility",
            "transparency",
            "guidelines",
        ],
    },
    "uncertain_or_mixed": {
        "label": "Uncertain or Mixed",
        "folder": "zz_uncertain_or_mixed",
        "keywords": [],
    },
}


def load_overrides(path: Path | None = None) -> dict:
    if path is None:
        return {}
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    return data.get("manual_assignments", {})


def _result(topic_id: str, topic: dict, method: str, confidence: str, notes: str) -> dict:
    return {
        "topic_id": topic_id,
        "topic_name": topic.get("label", topic_id),
        "topic_folder": topic.get("folder", topic_id),
        "assignment_method": method,
        "confidence": confidence,
        "notes": notes,
    }


# Topic-agnostic runtime defaults.
#
# The domain-specific list above is retained only as historical migration
# context while this prototype is being refactored. The public functions below
# intentionally override the earlier definitions so `chapmap` does not impose a
# biostatistics taxonomy unless the user passes one with `--topics`.
UNCERTAIN_TOPIC_ID = "uncertain_or_mixed"
UNCERTAIN_TOPIC = {
    "label": "Uncertain or Mixed",
    "folder": "zz_uncertain_or_mixed",
    "keywords": [],
}
DEFAULT_TOPICS = {UNCERTAIN_TOPIC_ID: UNCERTAIN_TOPIC}


def load_topics(path: Path | None = None) -> dict:
    if path is None:
        return DEFAULT_TOPICS.copy()
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    topics = data.get("topics", data) or {}
    topics.setdefault(UNCERTAIN_TOPIC_ID, UNCERTAIN_TOPIC)
    return topics


def classify_chapter(chapter_metadata: dict, topics: dict, overrides: dict) -> dict:
    file_name = Path(str(chapter_metadata.get("file_path", ""))).name
    stem = Path(file_name).stem
    title = str(chapter_metadata.get("chapter_title") or stem)
    if chapter_metadata.get("_forced_topic"):
        topic_id = str(chapter_metadata["_forced_topic"])
        topic = topics.get(topic_id, topics[UNCERTAIN_TOPIC_ID])
        return _result(
            topic_id, topic, "manual_heuristic", "uncertain", "administrative or reference material"
        )
    if file_name in overrides or stem in overrides:
        topic_id = overrides.get(file_name, overrides.get(stem))
        topic = topics.get(topic_id, topics[UNCERTAIN_TOPIC_ID])
        return _result(topic_id, topic, "manual_override", "high", "")

    candidates = {key: value for key, value in topics.items() if key != UNCERTAIN_TOPIC_ID}
    if not candidates:
        return _result(
            UNCERTAIN_TOPIC_ID,
            topics[UNCERTAIN_TOPIC_ID],
            "no_topics_configured",
            "uncertain",
            "provide --topics or --overrides for automatic grouping",
        )

    haystack = f"{title} {file_name} {chapter_metadata.get('source_id', '')}".lower()
    best_topic_id = UNCERTAIN_TOPIC_ID
    best_topic = topics[UNCERTAIN_TOPIC_ID]
    best_score = 0
    best_keyword = ""
    exact = False
    for topic_id, topic in candidates.items():
        for keyword in topic.get("keywords", []):
            needle = str(keyword).lower().strip()
            if not needle:
                continue
            if needle in haystack:
                score = 100
                exact = True
            else:
                score = fuzz.partial_ratio(needle, haystack)
            if score > best_score:
                best_score = score
                best_topic_id = topic_id
                best_topic = topic
                best_keyword = needle
    if exact or best_score >= 92:
        return _result(
            best_topic_id,
            best_topic,
            "keyword_similarity",
            "high",
            f"matched keyword: {best_keyword}",
        )
    if best_score >= 78:
        return _result(
            best_topic_id,
            best_topic,
            "fuzzy_similarity",
            "medium",
            f"matched keyword: {best_keyword}",
        )
    if best_score >= 68:
        return _result(
            best_topic_id, best_topic, "fuzzy_similarity", "low", f"matched keyword: {best_keyword}"
        )
    return _result(
        UNCERTAIN_TOPIC_ID,
        topics[UNCERTAIN_TOPIC_ID],
        "uncertain",
        "uncertain",
        "no reliable topic keyword match",
    )
