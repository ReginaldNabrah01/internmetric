"""
Core Employability Assessment and Explainable Internship Recommendation Engine.

Design principles aligned with the thesis:
1. Decision-support only: scores reflect alignment against system criteria,
   not an objective prediction of employment.
2. Four-state requirement evaluation:
   - MATCHED: recorded student evidence meets or exceeds requirement.
   - GAP: recorded student evidence is below required proficiency.
   - NO_EVIDENCE: student has not assessed/recorded this competency yet
     (explicitly distinguished from a confirmed deficit).
   - UNAVAILABLE: criterion is not specified in the internship posting.
3. Hybrid explainable scoring:
   - Weighted Structured Competency Match (45%)
   - NACE Career Readiness Cosine Alignment (20%)
   - TF-IDF Semantic Text Similarity via scikit-learn (20%)
   - Eligibility & Logistics Fit (15%)
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
import math

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from engine.ai_model import predict_ml_fit_score
from engine.competencies import (
    COMPETENCY_BY_CODE,
    NACE_CODES,
    PROFICIENCY_LABELS,
    TECHNICAL_CODES,
)

# Scoring weights (sum to 1.0)
WEIGHT_COMPETENCY = 0.45
WEIGHT_NACE = 0.20
WEIGHT_SEMANTIC = 0.20
WEIGHT_ELIGIBILITY = 0.15


@dataclass
class CriterionEvaluation:
    code: str
    name: str
    category: str
    required_level: Optional[int]
    student_level: Optional[int]
    status: str  # "MATCHED", "GAP", "NO_EVIDENCE", "UNAVAILABLE"
    importance: str  # "required" or "preferred"
    note: str


@dataclass
class RecommendationResult:
    internship_id: str
    title: str
    company: str
    org_type: str
    location: str
    work_mode: str
    domain: str
    duration: str
    stipend: str
    geo_scope: str  # "Ghana", "Global Remote", "Global Fully Sponsored", "International (Unsponsored)"
    sponsorship_summary: str
    overall_score: float
    competency_score: float
    nace_score: float
    semantic_score: float
    eligibility_score: float
    ml_fit_score: float
    source: str
    source_url: str
    eligibility_status: str  # "Eligible", "Conditional", "Ineligible"
    eligibility_reasons: List[str]
    matched_criteria: List[CriterionEvaluation]
    gap_criteria: List[CriterionEvaluation]
    no_evidence_criteria: List[CriterionEvaluation]
    unavailable_criteria: List[CriterionEvaluation]
    justification_summary: str
    action_plan: List[str]


def _clamp(val: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, val))


def assess_student_profile(profile: Dict[str, Any]) -> Dict[str, Any]:
    """
    Summarize a student's employability readiness profile based on recorded
    NACE competencies, technical competencies, academic details, and projects.
    """
    competencies: Dict[str, int] = profile.get("competencies", {})

    nace_assessed = [
        competencies[c]
        for c in NACE_CODES
        if competencies.get(c, 0) > 0
    ]
    tech_assessed = [
        competencies[c]
        for c in TECHNICAL_CODES
        if competencies.get(c, 0) > 0
    ]

    nace_avg = (sum(nace_assessed) / len(nace_assessed)) if nace_assessed else 0.0
    tech_avg = (sum(tech_assessed) / len(tech_assessed)) if tech_assessed else 0.0

    # Completeness across NACE (8) + at least 4 core technical competencies
    nace_completeness = len(nace_assessed) / len(NACE_CODES)
    tech_completeness = min(1.0, len(tech_assessed) / 5.0)
    has_bio_or_projects = 1.0 if (
        (profile.get("projects_summary") or "").strip()
        or (profile.get("coursework") or "").strip()
    ) else 0.0
    profile_completeness = round(
        (0.45 * nace_completeness + 0.35 * tech_completeness + 0.20 * has_bio_or_projects) * 100,
        1,
    )

    # Readiness index (0-100) reflecting recorded evidence only
    readiness_index = round(
        ((0.50 * (nace_avg / 4.0)) + (0.50 * (tech_avg / 4.0))) * 100,
        1,
    )

    strengths = [
        {
            "code": code,
            "name": COMPETENCY_BY_CODE[code].name,
            "category": COMPETENCY_BY_CODE[code].category,
            "level": level,
            "label": PROFICIENCY_LABELS.get(level, "Unknown"),
        }
        for code, level in competencies.items()
        if code in COMPETENCY_BY_CODE and level >= 3
    ]
    strengths.sort(key=lambda x: x["level"], reverse=True)

    developing = [
        {
            "code": code,
            "name": COMPETENCY_BY_CODE[code].name,
            "category": COMPETENCY_BY_CODE[code].category,
            "level": level,
            "label": PROFICIENCY_LABELS.get(level, "Unknown"),
        }
        for code, level in competencies.items()
        if code in COMPETENCY_BY_CODE and 1 <= level <= 2
    ]

    unassessed_nace = [
        {
            "code": code,
            "name": COMPETENCY_BY_CODE[code].name,
        }
        for code in NACE_CODES
        if competencies.get(code, 0) == 0
    ]

    unassessed_tech = [
        {
            "code": code,
            "name": COMPETENCY_BY_CODE[code].name,
        }
        for code in TECHNICAL_CODES
        if competencies.get(code, 0) == 0
    ]

    nace_breakdown = [
        {
            "code": code,
            "name": COMPETENCY_BY_CODE[code].name,
            "level": competencies.get(code, 0),
            "label": PROFICIENCY_LABELS.get(competencies.get(code, 0), "No Evidence / Unassessed"),
        }
        for code in NACE_CODES
    ]

    technical_breakdown = [
        {
            "code": code,
            "name": COMPETENCY_BY_CODE[code].name,
            "level": competencies.get(code, 0),
            "label": PROFICIENCY_LABELS.get(competencies.get(code, 0), "No Evidence / Unassessed"),
        }
        for code in TECHNICAL_CODES
    ]

    return {
        "student_name": profile.get("name", "Student"),
        "program": profile.get("program", ""),
        "year_of_study": profile.get("year_of_study", 3),
        "gpa": profile.get("gpa"),
        "readiness_index": readiness_index,
        "profile_completeness": profile_completeness,
        "nace_average": round(nace_avg, 2),
        "technical_average": round(tech_avg, 2),
        "assessed_nace_count": len(nace_assessed),
        "assessed_tech_count": len(tech_assessed),
        "strengths": strengths,
        "developing": developing,
        "unassessed_nace": unassessed_nace,
        "unassessed_tech": unassessed_tech,
        "nace_breakdown": nace_breakdown,
        "technical_breakdown": technical_breakdown,
    }


def _build_student_text(profile: Dict[str, Any]) -> str:
    """Build a normalized text representation of the student profile for TF-IDF."""
    parts = [
        profile.get("program", ""),
        profile.get("career_interests", ""),
        profile.get("coursework", ""),
        profile.get("projects_summary", ""),
        " ".join(profile.get("extra_skills", [])),
        (profile.get("cv_text") or "")[:4000],
    ]
    competencies: Dict[str, int] = profile.get("competencies", {})
    for code, level in competencies.items():
        if level > 0 and code in COMPETENCY_BY_CODE:
            # Repeat competency name proportionally to proficiency (1-4)
            comp_name = COMPETENCY_BY_CODE[code].name
            parts.append(" ".join([comp_name] * level))
    return " ".join(p for p in parts if p).strip()


def _build_internship_text(internship: Dict[str, Any]) -> str:
    """Build a normalized text representation of an internship posting for TF-IDF."""
    parts = [
        internship.get("title", ""),
        internship.get("domain", ""),
        internship.get("description", ""),
        " ".join(internship.get("eligible_programs", [])),
        " ".join(internship.get("keywords", [])),
    ]
    for code, req_level in internship.get("required_competencies", {}).items():
        if code in COMPETENCY_BY_CODE:
            parts.append(" ".join([COMPETENCY_BY_CODE[code].name] * max(1, req_level)))
    for code, pref_level in internship.get("preferred_competencies", {}).items():
        if code in COMPETENCY_BY_CODE:
            parts.append(COMPETENCY_BY_CODE[code].name)
    return " ".join(p for p in parts if p).strip()


def _compute_nace_cosine(
    student_comp: Dict[str, int],
    req_comp: Dict[str, int],
    pref_comp: Dict[str, int],
) -> float:
    """Compute cosine similarity over the 8 NACE competencies where specified."""
    target_vec = []
    student_vec = []
    any_nace_specified = False

    for code in NACE_CODES:
        target_val = req_comp.get(code, pref_comp.get(code, 0))
        if target_val > 0:
            any_nace_specified = True
        target_vec.append(float(target_val))
        student_vec.append(float(student_comp.get(code, 0)))

    if not any_nace_specified:
        # Fallback: average normalized NACE readiness if posting omitted NACE criteria
        assessed = [v for v in student_vec if v > 0]
        return (sum(assessed) / (len(assessed) * 4.0) * 100.0) if assessed else 0.0

    s_norm = math.sqrt(sum(v * v for v in student_vec))
    t_norm = math.sqrt(sum(v * v for v in target_vec))
    if s_norm == 0 or t_norm == 0:
        return 0.0

    dot = sum(s * t for s, t in zip(student_vec, target_vec))
    cos = dot / (s_norm * t_norm)

    # Also scale by magnitude fulfillment so a student with all 1s doesn't get 100%
    # against a requirement of all 4s
    magnitude_ratio = min(
        1.0,
        sum(min(s, t) for s, t in zip(student_vec, target_vec))
        / max(1.0, sum(target_vec)),
    )
    return round(_clamp((0.5 * cos + 0.5 * magnitude_ratio) * 100.0), 1)


_GHANA_LOCATIONS = (
    "ghana", "accra", "kumasi", "takoradi", "tema", "haatso", "legon",
    "spintex", "osu", "airport", "ridge", "kokomlemle", "cape coast",
)


def _classify_geo_mobility(internship: Dict[str, Any]) -> Tuple[str, str, bool]:
    """
    Apply Academic City International Mobility & Sponsorship Policy:
    - Inside Ghana: all work modes allowed.
    - Outside Ghana: must be Remote, OR provide full relocation sponsorship
      (travel, transport, food, living space/accommodation, and allowance).
    Returns (geo_scope, sponsorship_summary, allowed_for_ghana_student).
    """
    loc = (internship.get("location") or "").lower()
    mode = (internship.get("work_mode") or "").lower()
    pkg = internship.get("sponsorship_package") or {}

    if any(tok in loc for tok in _GHANA_LOCATIONS):
        return "Ghana", "", True

    if mode == "remote" or "remote" in loc:
        return "Global Remote", "Accessible remotely from Ghana (no relocation required)", True

    full_pkg = bool(
        pkg.get("full_travel")
        and pkg.get("living_space")
        and (pkg.get("food_allowance") or pkg.get("monthly_allowance"))
    )
    if full_pkg:
        summary = pkg.get("summary") or "Full travel, transport, food, living space & allowance covered"
        return "Global Fully Sponsored", summary, True

    return "International (Unsponsored)", "", False


def _evaluate_eligibility(
    profile: Dict[str, Any], internship: Dict[str, Any]
) -> Tuple[float, str, List[str], str, str]:
    """Evaluate academic year, GPA, program, work-mode, and international mobility eligibility."""
    reasons: List[str] = []
    score = 100.0
    ineligible = False
    conditional = False

    # 0. International Mobility & Sponsorship Policy
    geo_scope, sponsorship_summary, geo_allowed = _classify_geo_mobility(internship)
    if geo_scope == "Global Remote":
        reasons.append("Global Remote opportunity — accessible from Ghana.")
    elif geo_scope == "Global Fully Sponsored":
        reasons.append(f"International On-site with full sponsorship ({sponsorship_summary}).")
    elif not geo_allowed:
        ineligible = True
        score -= 60.0
        reasons.append(
            "International on-site/hybrid role outside Ghana without confirmed full travel, transport, food, living space, and allowance sponsorship."
        )

    # 1. Year of study check
    min_year = internship.get("min_year")
    student_year = profile.get("year_of_study")
    if min_year is None:
        reasons.append("Minimum academic level: Unavailable in posting.")
    elif student_year is None:
        conditional = True
        score -= 15.0
        reasons.append(f"Minimum Year {min_year} required; student year not provided.")
    elif student_year < min_year:
        ineligible = True
        score -= 50.0
        reasons.append(
            f"Year {student_year} is below minimum required Year {min_year}."
        )
    else:
        reasons.append(f"Academic level met (Year {student_year} >= Year {min_year}).")

    # 2. GPA check
    min_gpa = internship.get("min_gpa")
    student_gpa = profile.get("gpa")
    if min_gpa is None:
        reasons.append("Minimum GPA: Not specified in posting.")
    elif student_gpa is None:
        conditional = True
        score -= 15.0
        reasons.append(f"Minimum GPA {min_gpa:.2f} required; student GPA not provided.")
    elif student_gpa < min_gpa:
        ineligible = True
        score -= 40.0
        reasons.append(
            f"Recorded GPA ({student_gpa:.2f}) is below minimum ({min_gpa:.2f})."
        )
    else:
        reasons.append(f"GPA requirement met ({student_gpa:.2f} >= {min_gpa:.2f}).")

    # 3. Program alignment
    eligible_programs = [p.lower() for p in internship.get("eligible_programs", [])]
    student_prog = (profile.get("program") or "").lower().strip()
    if eligible_programs and student_prog:
        if any(ep in student_prog or student_prog in ep for ep in eligible_programs):
            reasons.append("Academic program aligns with eligible majors.")
        else:
            conditional = True
            score -= 20.0
            reasons.append(
                f"Program '{profile.get('program')}' is outside listed majors ({', '.join(internship.get('eligible_programs', []))})."
            )

    # 4. Work mode preference
    pref_mode = (profile.get("preferred_work_mode") or "Any").lower()
    post_mode = (internship.get("work_mode") or "").lower()
    if pref_mode != "any" and post_mode and pref_mode != post_mode:
        score -= 10.0
        reasons.append(
            f"Work mode ({internship.get('work_mode')}) differs from preference ({profile.get('preferred_work_mode')})."
        )

    score = _clamp(score)
    if ineligible:
        status = "Ineligible"
    elif conditional:
        status = "Conditional"
    else:
        status = "Eligible"

    return round(score, 1), status, reasons, geo_scope, sponsorship_summary


def recommend_internships(
    profile: Dict[str, Any],
    internships: List[Dict[str, Any]],
) -> List[RecommendationResult]:
    """
    Compare a student profile against all internship listings, detect
    competency gaps while distinguishing unassessed/missing evidence from
    confirmed deficits, rank opportunities, and generate grounded explanations.
    """
    if not internships:
        return []

    student_comp: Dict[str, int] = profile.get("competencies", {})
    student_text = _build_student_text(profile)
    internship_texts = [_build_internship_text(i) for i in internships]

    # Compute TF-IDF + Latent Semantic Analysis (TruncatedSVD) cosine similarity
    corpus = [student_text] + internship_texts
    if any(corpus):
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        tfidf_matrix = vectorizer.fit_transform(corpus)
        raw_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
        # Blend with LSA semantic projection when corpus has enough dimensions
        n_docs, n_terms = tfidf_matrix.shape
        n_comp = min(12, n_docs - 1, n_terms - 1)
        if n_comp >= 3:
            svd = TruncatedSVD(n_components=n_comp, random_state=42)
            lsa_matrix = svd.fit_transform(tfidf_matrix)
            lsa_sim = np.clip(cosine_similarity(lsa_matrix[0:1], lsa_matrix[1:]).flatten(), 0.0, 1.0)
            sim_scores = 0.65 * raw_sim + 0.35 * lsa_sim
        else:
            sim_scores = raw_sim
    else:
        sim_scores = np.zeros(len(internships))

    results: List[RecommendationResult] = []

    for idx, internship in enumerate(internships):
        req_comp: Dict[str, int] = internship.get("required_competencies", {})
        pref_comp: Dict[str, int] = internship.get("preferred_competencies", {})

        matched: List[CriterionEvaluation] = []
        gaps: List[CriterionEvaluation] = []
        no_evidence: List[CriterionEvaluation] = []
        unavailable: List[CriterionEvaluation] = []

        total_weight = 0.0
        earned_weight = 0.0

        # Evaluate required competencies (weight 2.0) and preferred (weight 1.0)
        all_target_codes: List[Tuple[str, int, str, float]] = []
        for code, lvl in req_comp.items():
            all_target_codes.append((code, lvl, "required", 2.0))
        for code, lvl in pref_comp.items():
            if code not in req_comp:
                all_target_codes.append((code, lvl, "preferred", 1.0))

        for code, req_lvl, importance, w in all_target_codes:
            comp_def = COMPETENCY_BY_CODE.get(code)
            comp_name = comp_def.name if comp_def else code
            comp_cat = comp_def.category if comp_def else "TECHNICAL"
            stud_lvl = student_comp.get(code, 0)

            total_weight += w
            if stud_lvl == 0:
                no_evidence.append(
                    CriterionEvaluation(
                        code=code,
                        name=comp_name,
                        category=comp_cat,
                        required_level=req_lvl,
                        student_level=0,
                        status="NO_EVIDENCE",
                        importance=importance,
                        note=f"Not yet assessed in profile (posting expects Level {req_lvl} - {PROFICIENCY_LABELS[req_lvl]}). Not treated as a confirmed deficit.",
                    )
                )
            elif stud_lvl >= req_lvl:
                earned_weight += w
                matched.append(
                    CriterionEvaluation(
                        code=code,
                        name=comp_name,
                        category=comp_cat,
                        required_level=req_lvl,
                        student_level=stud_lvl,
                        status="MATCHED",
                        importance=importance,
                        note=f"Meets {importance} level (Student: {stud_lvl}/4 vs Required: {req_lvl}/4).",
                    )
                )
            else:
                # Partial credit proportional to student level vs required level
                earned_weight += w * (stud_lvl / float(req_lvl)) * 0.75
                gaps.append(
                    CriterionEvaluation(
                        code=code,
                        name=comp_name,
                        category=comp_cat,
                        required_level=req_lvl,
                        student_level=stud_lvl,
                        status="GAP",
                        importance=importance,
                        note=f"Below {importance} level by {req_lvl - stud_lvl} tier(s) (Student: {stud_lvl}/4 vs Required: {req_lvl}/4).",
                    )
                )

        # Explicitly record unavailable metadata fields in the posting
        if internship.get("min_gpa") is None:
            unavailable.append(
                CriterionEvaluation(
                    code="meta_min_gpa",
                    name="Minimum GPA Requirement",
                    category="ELIGIBILITY",
                    required_level=None,
                    student_level=None,
                    status="UNAVAILABLE",
                    importance="required",
                    note="Not stated in the internship posting.",
                )
            )
        if not internship.get("stipend") or internship.get("stipend") == "Not Disclosed":
            unavailable.append(
                CriterionEvaluation(
                    code="meta_stipend",
                    name="Compensation / Stipend",
                    category="LOGISTICS",
                    required_level=None,
                    student_level=None,
                    status="UNAVAILABLE",
                    importance="preferred",
                    note="Stipend details not disclosed in posting.",
                )
            )

        competency_score = (
            round((earned_weight / total_weight) * 100.0, 1)
            if total_weight > 0
            else 50.0
        )
        nace_score = _compute_nace_cosine(student_comp, req_comp, pref_comp)
        semantic_score = round(_clamp(float(sim_scores[idx]) * 100.0 * 1.25), 1)
        eligibility_score, eligibility_status, eligibility_reasons, geo_scope, sponsorship_summary = _evaluate_eligibility(
            profile, internship
        )
        ml_fit_score = predict_ml_fit_score(profile, internship, float(sim_scores[idx]))

        rubric_score = (
            WEIGHT_COMPETENCY * competency_score
            + WEIGHT_NACE * nace_score
            + WEIGHT_SEMANTIC * semantic_score
            + WEIGHT_ELIGIBILITY * eligibility_score
        )
        # Blend 75% transparent rubric + 25% trained ML regressor for calibrated AI ranking
        overall_score = round(_clamp(0.75 * rubric_score + 0.25 * ml_fit_score), 1)

        # Build transparent, criterion-grounded justification
        summary_parts = [
            f"Overall alignment is {overall_score}% ({eligibility_status}).",
            f"Matched {len(matched)} of {len(all_target_codes)} listed competencies",
        ]
        if gaps:
            top_gaps = ", ".join(g.name for g in gaps[:3])
            summary_parts.append(f"with {len(gaps)} recorded gap(s) ({top_gaps})")
        if no_evidence:
            summary_parts.append(
                f"and {len(no_evidence)} unassessed requirement(s) lacking profile evidence"
            )
        justification_summary = " ".join(summary_parts) + "."

        # Actionable next steps
        action_plan: List[str] = []
        for g in gaps[:3]:
            action_plan.append(
                f"Strengthen {g.name} from Level {g.student_level} to Level {g.required_level} ({PROFICIENCY_LABELS[g.required_level]}) via targeted coursework or a portfolio project."
            )
        if no_evidence:
            unassessed_names = ", ".join(ne.name for ne in no_evidence[:3])
            action_plan.append(
                f"Update your profile assessment for: {unassessed_names} so the system can verify whether you meet these criteria."
            )
        if eligibility_status == "Ineligible":
            action_plan.append(
                "Review eligibility constraints (year of study or GPA) before applying, or consult Academic City Career Services for alternative pathways."
            )
        if not action_plan:
            action_plan.append(
                "Your recorded competencies align well with this posting. Prepare a tailored CV highlighting your relevant projects for Career Services review."
            )

        results.append(
            RecommendationResult(
                internship_id=internship["id"],
                title=internship["title"],
                company=internship["company"],
                org_type=internship.get("org_type", "Company"),
                location=internship["location"],
                work_mode=internship["work_mode"],
                domain=internship["domain"],
                duration=internship["duration"],
                stipend=internship.get("stipend", "Not Disclosed"),
                geo_scope=geo_scope,
                sponsorship_summary=sponsorship_summary,
                overall_score=overall_score,
                competency_score=competency_score,
                nace_score=nace_score,
                semantic_score=semantic_score,
                eligibility_score=eligibility_score,
                ml_fit_score=ml_fit_score,
                source=internship.get("source", "Curated Ghana"),
                source_url=internship.get("source_url", ""),
                eligibility_status=eligibility_status,
                eligibility_reasons=eligibility_reasons,
                matched_criteria=matched,
                gap_criteria=gaps,
                no_evidence_criteria=no_evidence,
                unavailable_criteria=unavailable,
                justification_summary=justification_summary,
                action_plan=action_plan,
            )
        )

    # Sort: Eligible/Conditional before Ineligible, then by overall_score descending
    eligibility_rank = {"Eligible": 0, "Conditional": 1, "Ineligible": 2}
    results.sort(
        key=lambda r: (eligibility_rank.get(r.eligibility_status, 3), -r.overall_score)
    )
    return results
