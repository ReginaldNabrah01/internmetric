"""
In-Scope External Public Dataset Validation for the Academic City University
AI-Based Employability Assessment and Internship Recommendation System.

Evaluates ONLY datasets directly aligned with project scope (CV NLP extraction
and public internship/job taxonomy mapping — NO employment outcome prediction):
  1. datasets/UpdatedResumeDataSet.csv (962 real resumes, 25 categories)
  2. datasets/arbeitnow_live_jobs.json (300 live public job postings)
"""

import json
import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline

from engine.live_feeds import _extract_skills_from_text

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "datasets")


def benchmark_resume_corpus() -> dict:
    path = os.path.join(DATA_DIR, "UpdatedResumeDataSet.csv")
    df = pd.read_csv(path, encoding="utf-8", errors="ignore")
    df = df.dropna(subset=["Resume", "Category"])
    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(stop_words="english", max_features=3000, ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_validate(pipe, df["Resume"], df["Category"], cv=cv, scoring=["accuracy", "f1_macro"])
    return {
        "dataset": "UpdatedResumeDataSet.csv (Kaggle Resume Corpus)",
        "rows": int(len(df)),
        "categories": int(df["Category"].nunique()),
        "cv_5fold_accuracy": round(float(scores["test_accuracy"].mean()), 4),
        "cv_5fold_macro_f1": round(float(scores["test_f1_macro"].mean()), 4),
    }


def benchmark_live_jobs_taxonomy() -> dict:
    path = os.path.join(DATA_DIR, "arbeitnow_live_jobs.json")
    with open(path, "r", encoding="utf-8") as f:
        jobs = json.load(f)
    mapped = 0
    for j in jobs:
        text = f"{j.get('title', '')} {j.get('description', '')}"
        req, pref = _extract_skills_from_text(text)
        if req or pref:
            mapped += 1
    return {
        "dataset": "arbeitnow_live_jobs.json (Live Public Job Board Snapshot)",
        "rows": len(jobs),
        "jobs_mapped_to_taxonomy": mapped,
        "coverage_pct": round((mapped / max(1, len(jobs))) * 100.0, 2),
    }


def main() -> None:
    results = {
        "resume_benchmark": benchmark_resume_corpus(),
        "live_jobs_benchmark": benchmark_live_jobs_taxonomy(),
    }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
