"""
Comprehensive Evaluation & Chart Generation Script for Chapter 4 of the Thesis.

Evaluates:
1. 120-profile (1,800-pair) Synthetic Benchmark ML Model Comparison (5-fold CV)
2. 6 Core Synthetic Academic City Student Profiles x 15 Curated Internships
3. 3 Sample CV End-to-End Ingestion & Recommendation Tests (PDF/DOCX)

Saves publication-ready figures to docs/figures/.
"""

from datetime import date
import json
import os
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["font.serif"] = ["Times New Roman"]
import numpy as np

from engine.ai_model import train_and_evaluate_models
from engine.cv_parser import parse_cv_file
from engine.matcher import assess_student_profile, recommend_internships
from engine.seed_data import SEED_INTERNSHIPS, SYNTHETIC_PROFILES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT, "docs", "figures")
SAMPLES_DIR = os.path.join(ROOT, "static", "samples")
os.makedirs(FIG_DIR, exist_ok=True)


def main() -> None:
    # 1. Train & benchmark ML models on 1,800 synthetic pairs
    bundle = train_and_evaluate_models(save=True)
    print("=== ML MODEL 5-FOLD CV BENCHMARK (1,800 PAIRS) ===")
    print(json.dumps({
        "best_model": bundle["best_model_name"],
        "metrics": bundle["metrics"],
        "feature_importances": bundle["feature_importances"],
    }, indent=2))

    # 2. Evaluate 6 core synthetic profiles
    summary_rows = []
    score_matrix = []
    profile_labels = []

    for prof in SYNTHETIC_PROFILES:
        t0 = time.perf_counter()
        assessment = assess_student_profile(prof)
        recs = recommend_internships(prof, SEED_INTERNSHIPS)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        top = recs[0]
        summary_rows.append({
            "id": prof["id"],
            "name": prof["name"].split(" (")[0],
            "year": prof["year_of_study"],
            "gpa": prof["gpa"],
            "readiness_index": assessment["readiness_index"],
            "completeness": assessment["profile_completeness"],
            "top_internship": f"{top.internship_id} ({top.title})",
            "top_score": top.overall_score,
            "top_ml_score": top.ml_fit_score,
            "top_eligibility": top.eligibility_status,
            "eligible_count": sum(1 for r in recs if r.eligibility_status == "Eligible"),
            "conditional_count": sum(1 for r in recs if r.eligibility_status == "Conditional"),
            "ineligible_count": sum(1 for r in recs if r.eligibility_status == "Ineligible"),
            "top_matched": len(top.matched_criteria),
            "top_gaps": len(top.gap_criteria),
            "top_no_evidence": len(top.no_evidence_criteria),
            "latency_ms": round(elapsed_ms, 2),
        })

        by_id = {r.internship_id: r.overall_score for r in recs}
        score_matrix.append([by_id[i["id"]] for i in SEED_INTERNSHIPS])
        profile_labels.append(f"{prof['id']} ({prof['name'].split(' ')[0]})")

    print("=== 6 SYNTHETIC PROFILES EVALUATION ===")
    print(json.dumps(summary_rows, indent=2))

    # 3. End-to-end CV Upload -> Parse -> Recommend Benchmark
    cv_rows = []
    for fn in ("kwame_amankwah_cs.pdf", "richard_homiah_it.docx", "reginald_nabrah_cs.pdf"):
        path = os.path.join(SAMPLES_DIR, fn)
        with open(path, "rb") as fh:
            parsed = parse_cv_file(fn, fh.read(), today=date(2026, 11, 22))
        recs = recommend_internships(parsed["profile"], SEED_INTERNSHIPS)
        top = recs[0]
        cv_rows.append({
            "file": fn,
            "method": parsed["source"]["extraction_method"],
            "name": parsed["profile"]["name"],
            "program": parsed["profile"]["program"],
            "year": parsed["profile"]["year_of_study"],
            "gpa": parsed["profile"]["gpa"],
            "competencies_detected": parsed["stats"]["competencies_with_evidence"],
            "top_internship": f"{top.internship_id} ({top.title})",
            "top_score": top.overall_score,
        })
    print("=== END-TO-END CV UPLOAD BENCHMARK ===")
    print(json.dumps(cv_rows, indent=2))

    # Chart 1: Readiness vs Top-1 Match
    fig, ax = plt.subplots(figsize=(9, 4.8))
    x = np.arange(len(summary_rows))
    width = 0.35
    b1 = ax.bar(x - width / 2, [r["readiness_index"] for r in summary_rows], width, label="Employability Readiness Index (%)", color="#1e293b")
    b2 = ax.bar(x + width / 2, [r["top_score"] for r in summary_rows], width, label="Top-1 Hybrid AI Match Score (%)", color="#9e1b32")
    ax.set_ylabel("Score (%)")
    ax.set_title("Readiness Index vs. Top-1 AI Internship Alignment Across Synthetic Profiles")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{r['id']}\n({r['name']})" for r in summary_rows], fontsize=8.5)
    ax.set_ylim(0, 108)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for b in list(b1) + list(b2):
        h = b.get_height()
        ax.annotate(f"{h:.1f}", xy=(b.get_x() + b.get_width() / 2, h), xytext=(0, 3),
                    textcoords="offset points", ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "readiness_vs_top_match.png"), dpi=200)
    plt.close()

    # Chart 2: Heatmap
    fig, ax = plt.subplots(figsize=(12, 5.2))
    mat = np.array(score_matrix)
    im = ax.imshow(mat, cmap="YlOrRd", aspect="auto", vmin=20, vmax=95)
    ax.set_yticks(np.arange(len(profile_labels)))
    ax.set_yticklabels(profile_labels, fontsize=9)
    ax.set_xticks(np.arange(len(SEED_INTERNSHIPS)))
    ax.set_xticklabels([i["id"] for i in SEED_INTERNSHIPS], rotation=45, ha="right", fontsize=8.5)
    ax.set_title("Hybrid AI Alignment Score Matrix (%) Across 6 Synthetic Profiles and 15 Internships")
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            ax.text(j, i, f"{val:.0f}", ha="center", va="center", color="white" if val > 68 else "black", fontsize=7.5)
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Overall AI Match Score (%)")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "alignment_heatmap.png"), dpi=200)
    plt.close()

    # Chart 3: ML Model 5-Fold CV Comparison
    names = list(bundle["metrics"].keys())
    r2s = [bundle["metrics"][n]["r2"] for n in names]
    maes = [bundle["metrics"][n]["mae"] for n in names]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.2))
    bars_r2 = ax1.bar(names, r2s, color=["#64748b", "#334155", "#9e1b32"])
    ax1.set_title("5-Fold CV R² (Higher is Better)")
    ax1.set_ylim(0.8, 1.01)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for b in bars_r2:
        ax1.annotate(f"{b.get_height():.4f}", xy=(b.get_x() + b.get_width() / 2, b.get_height()),
                     xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8.5)

    bars_mae = ax2.bar(names, maes, color=["#64748b", "#334155", "#9e1b32"])
    ax2.set_title("5-Fold CV MAE in Score Points (Lower is Better)")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for b in bars_mae:
        ax2.annotate(f"{b.get_height():.2f}", xy=(b.get_x() + b.get_width() / 2, b.get_height()),
                     xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8.5)

    plt.suptitle("ML Fit Regressor Benchmark (1,800 Synthetic Student-Internship Pairs)", fontsize=11, weight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "ml_model_comparison.png"), dpi=200)
    plt.close()
    print(f"Charts saved to {FIG_DIR}")


if __name__ == "__main__":
    main()
