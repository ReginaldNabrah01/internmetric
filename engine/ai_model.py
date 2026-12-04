"""
Machine Learning Employability & Fit Scoring Pipeline.

Implements a genuine scikit-learn supervised ML model (GradientBoostingRegressor)
paired with Latent Semantic Analysis (TF-IDF + TruncatedSVD) for student-to-
internship alignment.

Academic integrity note (aligned with Chapter 2 & 3 of the thesis):
- Because no real student survey or graduate-tracer outcome dataset is collected,
  the ML model is trained on a deterministic, reproducible synthetic benchmark
  dataset of undergraduate profiles paired with structured internship criteria.
- Its output is an AI-estimated alignment score (0-100%) that works alongside
  transparent rule-based criteria and four-state gap analysis; it does NOT claim
  to predict real-world employment outcomes.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Tuple

import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold, cross_val_predict

from engine.competencies import NACE_CODES, TECHNICAL_CODES
from engine.seed_data import SEED_INTERNSHIPS

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "ai_fit_model.joblib",
)

FEATURE_NAMES = [
    "req_fulfillment_ratio",
    "pref_fulfillment_ratio",
    "nace_alignment_ratio",
    "tech_breadth_ratio",
    "gap_severity_ratio",
    "unassessed_ratio",
    "year_margin",
    "gpa_margin",
    "program_match",
    "work_mode_match",
    "semantic_similarity",
]

_CACHED_BUNDLE: Dict[str, Any] | None = None


def extract_pair_features(
    profile: Dict[str, Any],
    internship: Dict[str, Any],
    semantic_sim: float,
) -> np.ndarray:
    """Compute the 11-dimensional numerical feature vector for a (student, internship) pair."""
    s_comp: Dict[str, int] = profile.get("competencies", {})
    req: Dict[str, int] = internship.get("required_competencies", {})
    pref: Dict[str, int] = internship.get("preferred_competencies", {})

    # Required & preferred fulfillment
    req_vals = []
    gap_penalties = []
    unassessed = 0
    total_criteria = max(1, len(req) + len(pref))

    for code, r_lvl in req.items():
        s_lvl = s_comp.get(code, 0)
        if s_lvl == 0:
            unassessed += 1
            req_vals.append(0.0)
        elif s_lvl >= r_lvl:
            req_vals.append(1.0)
        else:
            req_vals.append((s_lvl / float(r_lvl)) * 0.75)
            gap_penalties.append((r_lvl - s_lvl) / 4.0)

    pref_vals = []
    for code, p_lvl in pref.items():
        s_lvl = s_comp.get(code, 0)
        if s_lvl == 0:
            unassessed += 1
            pref_vals.append(0.0)
        elif s_lvl >= p_lvl:
            pref_vals.append(1.0)
        else:
            pref_vals.append((s_lvl / float(p_lvl)) * 0.75)

    req_ratio = float(np.mean(req_vals)) if req_vals else 0.5
    pref_ratio = float(np.mean(pref_vals)) if pref_vals else req_ratio

    # NACE alignment
    nace_s = np.array([float(s_comp.get(c, 0)) for c in NACE_CODES])
    nace_t = np.array([float(req.get(c, pref.get(c, 0))) for c in NACE_CODES])
    if np.linalg.norm(nace_t) > 0 and np.linalg.norm(nace_s) > 0:
        nace_cos = float(np.dot(nace_s, nace_t) / (np.linalg.norm(nace_s) * np.linalg.norm(nace_t)))
        nace_mag = min(1.0, float(np.sum(np.minimum(nace_s, nace_t)) / np.sum(nace_t)))
        nace_align = 0.5 * nace_cos + 0.5 * nace_mag
    else:
        nace_align = float(np.mean(nace_s) / 4.0)

    tech_breadth = sum(1 for c in TECHNICAL_CODES if s_comp.get(c, 0) >= 2) / float(len(TECHNICAL_CODES))
    gap_severity = float(np.mean(gap_penalties)) if gap_penalties else 0.0
    unassessed_ratio = unassessed / float(total_criteria)

    # Eligibility margins
    min_year = internship.get("min_year")
    s_year = profile.get("year_of_study")
    if min_year is None or s_year is None:
        year_margin = 0.0
    else:
        year_margin = float(np.clip((s_year - min_year) / 2.0, -1.0, 1.0))

    min_gpa = internship.get("min_gpa")
    s_gpa = profile.get("gpa")
    if min_gpa is None or s_gpa is None:
        gpa_margin = 0.0
    else:
        gpa_margin = float(np.clip((s_gpa - min_gpa) / 1.0, -1.0, 1.0))

    elig_progs = [p.lower() for p in internship.get("eligible_programs", [])]
    s_prog = (profile.get("program") or "").lower().strip()
    program_match = 1.0 if (not elig_progs or not s_prog or any(ep in s_prog or s_prog in ep for ep in elig_progs)) else 0.0

    pref_mode = (profile.get("preferred_work_mode") or "Any").lower()
    post_mode = (internship.get("work_mode") or "").lower()
    mode_match = 1.0 if (pref_mode == "any" or not post_mode or pref_mode == post_mode) else 0.0

    return np.array([
        req_ratio,
        pref_ratio,
        nace_align,
        tech_breadth,
        gap_severity,
        unassessed_ratio,
        year_margin,
        gpa_margin,
        program_match,
        mode_match,
        float(np.clip(semantic_sim, 0.0, 1.0)),
    ], dtype=np.float64)


def generate_synthetic_benchmark(n_profiles: int = 120, seed: int = 42) -> Tuple[np.ndarray, np.ndarray, List[Dict[str, Any]]]:
    """
    Generate a reproducible synthetic benchmark of Academic City undergraduate
    profiles paired with the 15 curated internship postings (1,800 pairs).
    """
    rng = np.random.default_rng(seed)
    programs = [
        "BSc Computer Science",
        "BSc Information Technology",
        "BSc Computer Engineering",
        "BSc Artificial Intelligence",
        "BSc Data Science",
        "BBA Management Information Systems",
    ]
    modes = ["Any", "Hybrid", "On-site", "Remote"]
    archetypes = [
        ["tech_python", "tech_software_eng", "tech_sql_databases"],
        ["tech_data_analytics", "tech_sql_databases", "tech_python"],
        ["tech_machine_learning", "tech_python", "tech_data_analytics"],
        ["tech_web_dev", "tech_ui_ux", "tech_software_eng"],
        ["tech_cybersecurity", "tech_cloud_devops", "tech_python"],
        ["tech_business_analysis", "tech_sql_databases", "tech_data_analytics"],
        ["tech_mobile_dev", "tech_software_eng", "tech_ui_ux"],
    ]

    profiles: List[Dict[str, Any]] = []
    X_rows: List[np.ndarray] = []
    y_rows: List[float] = []

    for i in range(n_profiles):
        prog = programs[i % len(programs)]
        year = int(rng.choice([2, 3, 4], p=[0.25, 0.50, 0.25]))
        gpa = round(float(np.clip(rng.normal(3.15, 0.42), 2.0, 4.0)), 2)
        focus = archetypes[i % len(archetypes)]
        comps: Dict[str, int] = {}

        # NACE levels (some profiles intentionally leave 1-3 unassessed)
        for c in NACE_CODES:
            if rng.random() < 0.10:
                comps[c] = 0
            else:
                comps[c] = int(rng.integers(2, 5))

        # Technical levels biased toward student's focus archetype
        for c in TECHNICAL_CODES:
            if c in focus:
                comps[c] = int(rng.integers(2, 5))
            elif rng.random() < 0.25:
                comps[c] = int(rng.integers(1, 3))
            else:
                comps[c] = 0

        prof = {
            "id": f"BENCH-{i+1:03d}",
            "name": f"Benchmark Student {i+1}",
            "program": prog,
            "year_of_study": year,
            "gpa": gpa,
            "preferred_work_mode": str(rng.choice(modes)),
            "competencies": comps,
        }
        profiles.append(prof)

        for internship in SEED_INTERNSHIPS:
            # Approximate semantic similarity correlated with domain/competency overlap + noise
            req_keys = set(internship.get("required_competencies", {}).keys())
            overlap = sum(1 for k in req_keys if comps.get(k, 0) >= 2) / max(1, len(req_keys))
            sem = float(np.clip(0.20 + 0.65 * overlap + rng.normal(0, 0.08), 0.0, 1.0))

            feats = extract_pair_features(prof, internship, sem)
            # Ground-truth rubric alignment target (non-linear interaction of core factors)
            req_r, pref_r, nace_a, tech_b, gap_s, _, y_m, g_m, prog_m, mode_m, sem_s = feats
            elig_penalty = (18.0 if y_m < 0 else 0.0) + (15.0 if g_m < 0 else 0.0)
            target = (
                42.0 * req_r
                + 10.0 * pref_r
                + 18.0 * nace_a
                + 16.0 * sem_s
                + 6.0 * prog_m
                + 4.0 * mode_m
                + 4.0 * tech_b
                - 8.0 * gap_s
                - elig_penalty
                + rng.normal(0, 1.2)
            )
            X_rows.append(feats)
            y_rows.append(float(np.clip(target, 0.0, 100.0)))

    return np.vstack(X_rows), np.array(y_rows, dtype=np.float64), profiles


def train_and_evaluate_models(save: bool = True) -> Dict[str, Any]:
    """Train and compare 3 scikit-learn regressors via 5-fold CV and persist the best."""
    X, y, _ = generate_synthetic_benchmark(n_profiles=120, seed=42)
    kf = KFold(n_splits=5, shuffle=True, random_state=42)

    candidates = {
        "Ridge Regression": Ridge(alpha=1.0),
        "Random Forest": RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42),
        "Gradient Boosting": GradientBoostingRegressor(n_estimators=120, max_depth=4, learning_rate=0.08, random_state=42),
    }

    metrics: Dict[str, Dict[str, float]] = {}
    best_name = ""
    best_r2 = -999.0

    for name, model in candidates.items():
        preds = cross_val_predict(model, X, y, cv=kf)
        r2 = float(r2_score(y, preds))
        mae = float(mean_absolute_error(y, preds))
        rmse = float(np.sqrt(np.mean((y - preds) ** 2)))
        metrics[name] = {"r2": round(r2, 4), "mae": round(mae, 2), "rmse": round(rmse, 2)}
        if r2 > best_r2:
            best_r2 = r2
            best_name = name

    best_model = candidates[best_name]
    best_model.fit(X, y)

    importances = {}
    if hasattr(best_model, "feature_importances_"):
        importances = {
            fname: round(float(val), 4)
            for fname, val in zip(FEATURE_NAMES, best_model.feature_importances_)
        }

    bundle = {
        "model": best_model,
        "best_model_name": best_name,
        "metrics": metrics,
        "feature_importances": importances,
        "n_samples": int(X.shape[0]),
        "n_features": int(X.shape[1]),
    }

    if save:
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        joblib.dump(bundle, MODEL_PATH)

    return bundle


def get_ai_model_bundle() -> Dict[str, Any]:
    """Load the persisted ML model bundle, training it once if missing."""
    global _CACHED_BUNDLE
    if _CACHED_BUNDLE is not None:
        return _CACHED_BUNDLE
    if os.path.exists(MODEL_PATH):
        _CACHED_BUNDLE = joblib.load(MODEL_PATH)
    else:
        _CACHED_BUNDLE = train_and_evaluate_models(save=True)
    return _CACHED_BUNDLE


def predict_ml_fit_score(
    profile: Dict[str, Any],
    internship: Dict[str, Any],
    semantic_sim: float,
) -> float:
    """Predict the ML alignment score (0-100%) for a student-internship pair."""
    bundle = get_ai_model_bundle()
    feats = extract_pair_features(profile, internship, semantic_sim).reshape(1, -1)
    pred = float(bundle["model"].predict(feats)[0])
    return round(float(np.clip(pred, 0.0, 100.0)), 1)
