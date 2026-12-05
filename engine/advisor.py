"""
AI Employability Advisor & Opportunity-Expansion Coach.

Analyzes a student's profile across ALL evaluated internships to provide
concrete, data-backed advice on:
1. Highest-leverage skills to improve (what-if simulation showing how many
   additional high-match roles open up if a student raises a competency by +1).
2. Exact Academic City University BSc. CS courses to take to close top gaps.
3. Unassessed ("No Evidence") profile quick-wins to verify on their CV.
4. Eligibility & application strategy tailored to their year and CGPA.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from engine.acity_curriculum import courses_for_competency
from engine.competencies import COMPETENCY_BY_CODE, PROFICIENCY_LABELS


def generate_ai_advice(
    profile: Dict[str, Any],
    assessment: Dict[str, Any],
    recommendations: List[Any],
) -> Dict[str, Any]:
    """Build a structured, actionable AI Career Advice report for the student."""
    gap_counter: Counter[str] = Counter()
    no_ev_counter: Counter[str] = Counter()
    gap_roles: Dict[str, List[str]] = {}
    no_ev_roles: Dict[str, List[str]] = {}

    eligible_recs = [r for r in recommendations if r.eligibility_status == "Eligible"]
    near_miss_recs = [r for r in recommendations if r.eligibility_status != "Eligible"]

    # Focus on top 15 internships (or all eligible) to find highest-impact blockers
    focus_pool = recommendations[:18]
    for r in focus_pool:
        for g in r.gap_criteria:
            gap_counter[g.code] += 2 if g.importance == "required" else 1
            gap_roles.setdefault(g.code, []).append(r.title)
        for ne in r.no_evidence_criteria:
            no_ev_counter[ne.code] += 2 if ne.importance == "required" else 1
            no_ev_roles.setdefault(ne.code, []).append(r.title)

    # 1. Top skill upgrades to unlock more opportunities
    priority_upgrades: List[Dict[str, Any]] = []
    student_comp = profile.get("competencies", {})
    for code, _ in gap_counter.most_common(4):
        comp = COMPETENCY_BY_CODE.get(code)
        if not comp:
            continue
        cur_lvl = student_comp.get(code, 0)
        target_lvl = min(4, max(cur_lvl + 1, 3))
        affected = list(dict.fromkeys(gap_roles.get(code, [])))
        courses = courses_for_competency(code)
        priority_upgrades.append({
            "code": code,
            "name": comp.name,
            "current_level": cur_lvl,
            "target_level": target_lvl,
            "roles_impacted": len(affected),
            "sample_roles": affected[:3],
            "acity_courses": courses,
            "advice": (
                f"Upgrade {comp.name} from Level {cur_lvl} ({PROFICIENCY_LABELS[cur_lvl]}) "
                f"to Level {target_lvl} ({PROFICIENCY_LABELS[target_lvl]}) to strengthen your fit "
                f"for {len(affected)} recommended role(s), including {', '.join(affected[:2])}."
            ),
        })

    # 2. CV & profile quick-wins (unassessed competencies frequently requested)
    cv_quick_wins: List[Dict[str, Any]] = []
    for code, _ in no_ev_counter.most_common(4):
        comp = COMPETENCY_BY_CODE.get(code)
        if not comp:
            continue
        affected = list(dict.fromkeys(no_ev_roles.get(code, [])))
        courses = courses_for_competency(code)
        cv_quick_wins.append({
            "code": code,
            "name": comp.name,
            "roles_impacted": len(affected),
            "acity_courses": courses,
            "advice": (
                f"{comp.name} is requested by {len(affected)} top posting(s) but has no recorded "
                f"evidence in your profile yet. If you have coursework or project experience, add it "
                f"to your CV and update your profile level."
            ),
        })

    # 3. Strategic narrative tips (GPA, year, completeness, Career Services)
    strategic_tips: List[str] = []
    completeness = assessment.get("profile_completeness", 0.0)
    if completeness < 80.0:
        strategic_tips.append(
            f"Your profile completeness is {completeness}%. Adding your relevant ACity coursework, "
            f"academic projects, and rating unassessed NACE skills will immediately improve AI match accuracy."
        )

    gpa = profile.get("gpa")
    if gpa is None:
        strategic_tips.append(
            "You have not entered a CGPA yet. Adding your CGPA removes 'Conditional' flags on internships with GPA cutoffs."
        )
    elif gpa < 3.0:
        gpa_blocked = sum(
            1 for r in near_miss_recs if any("gpa" in reason.lower() and "below" in reason.lower() for reason in r.eligibility_reasons)
        )
        if gpa_blocked:
            strategic_tips.append(
                f"Your recorded CGPA ({gpa:.2f}) currently restricts {gpa_blocked} posting(s) requiring 3.0+. "
                f"Prioritize the {len(eligible_recs)} eligible internships with no GPA cutoff and highlight strong GitHub/portfolio projects."
            )

    year = profile.get("year_of_study")
    if year is not None and year <= 2:
        strategic_tips.append(
            f"As a Year {year} student, focus on foundational internships ({len(eligible_recs)} eligible now) "
            f"and campus roles while building portfolio projects ahead of Year 3/4 industry attachments."
        )

    if not strategic_tips:
        strategic_tips.append(
            f"You qualify for {len(eligible_recs)} of {len(recommendations)} evaluated internships. "
            f"Shortlist your top 3–5 matches, tailor your CV bullet points to their matched skills, and book a mock interview with Academic City Career Services."
        )

    headline = (
        f"You are currently eligible for {len(eligible_recs)} of {len(recommendations)} opportunities. "
        + (
            f"Closing your top {min(2, len(priority_upgrades))} skill gap(s) and documenting unassessed skills "
            f"will unlock higher match scores across the catalogue."
            if (priority_upgrades or cv_quick_wins)
            else "Your recorded competencies align strongly with top internships, focus on tailored applications."
        )
    )

    return {
        "headline": headline,
        "eligible_count": len(eligible_recs),
        "total_opportunities": len(recommendations),
        "priority_upgrades": priority_upgrades,
        "cv_quick_wins": cv_quick_wins,
        "strategic_tips": strategic_tips,
    }
