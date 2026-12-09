"""
Live Internship Data Ingestion Module.

Fetches real, live, publicly available internship and entry-level opportunities
from public no-auth JSON job APIs (Remotive and Arbeitnow), strips HTML, maps
each posting's text onto the system's 19-competency taxonomy using the shared
lexicon, explicitly preserves unavailable fields (e.g., min_gpa=None,
stipend='Not Disclosed'), and returns structured internship records ready for
SQLite persistence and live AI recommendation.
"""

from __future__ import annotations

import html
import json
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

from engine.cv_parser import _NACE_RX, _TECH_RX, _find_hits

USER_AGENT = "InternMetric/3.0 (Academic City University FYP)"
_HTML_TAG = re.compile(r"<[^>]+>")
_INTERN_WORDS = re.compile(r"\b(intern|internship|trainee|graduate|junior|entry[\s-]?level|apprentice)\b", re.I)


def _strip_html(raw: str) -> str:
    text = _HTML_TAG.sub(" ", raw or "")
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _infer_domain(title: str, desc: str) -> str:
    blob = f"{title} {desc}".lower()
    if any(k in blob for k in ("machine learning", "ai ", "nlp", "deep learning", "artificial intelligence")):
        return "Artificial Intelligence"
    if any(k in blob for k in ("data analyst", "data science", "analytics", "business intelligence", "sql", "tableau")):
        return "Data Analytics"
    if any(k in blob for k in ("cyber", "security", "soc ", "network")):
        return "Cybersecurity"
    if any(k in blob for k in ("devops", "cloud", "aws", "kubernetes", "docker", "sre")):
        return "Cloud & DevOps"
    if any(k in blob for k in ("flutter", "android", "ios", "mobile", "react native")):
        return "Mobile Development"
    if any(k in blob for k in ("ui/ux", "ux ", "figma", "product design", "ui design", "graphic design")):
        return "UI/UX Design"
    if any(k in blob for k in ("frontend", "front-end", "react", "web developer", "full-stack", "fullstack")):
        return "Web Development"
    if any(k in blob for k in ("marketing", "social media", "content", "seo", "brand", "public relations", "copywrit")):
        return "Marketing & Communications"
    if any(k in blob for k in ("finance", "accounting", "audit", "financial", "payroll", "bookkeep")):
        return "Finance & Accounting"
    if any(k in blob for k in ("human resources", "recruiter", "talent", "people operations", "hr ")):
        return "Human Resources"
    if any(k in blob for k in ("business analyst", "product manager", "systems analyst", "operations", "account manager", "customer")):
        return "Business Analysis"
    return "Software Engineering"


def _extract_posting_competencies(title: str, desc: str) -> Tuple[Dict[str, int], Dict[str, int], List[str]]:
    """Map posting text to required (level 2-3) and preferred competencies."""
    rows = [("posting", title), ("posting", desc[:3500])]
    required: Dict[str, int] = {}
    preferred: Dict[str, int] = {}
    keywords: List[str] = []

    for code, patterns in _TECH_RX.items():
        hits = _find_hits(rows, patterns)
        if not hits:
            continue
        for h in hits:
            if h["term"] not in keywords:
                keywords.append(h["term"])
        if len(hits) >= 2 or any(h["term"].lower() in title.lower() for h in hits):
            required[code] = 3 if len(hits) >= 3 else 2
        else:
            preferred[code] = 2

    for code, patterns in _NACE_RX.items():
        hits = _find_hits(rows, patterns)
        if not hits:
            continue
        if len(hits) >= 2:
            required[code] = 3
        else:
            preferred[code] = 2

    # Ensure every live posting has at least baseline NACE communication/teamwork
    if not any(c.startswith("nace_") for c in required):
        required["nace_communication"] = 2
        required["nace_teamwork"] = 2

    return required, preferred, keywords[:12]


def _fetch_json(url: str, timeout: int = 8) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def fetch_remotive_jobs(limit: int = 12) -> List[Dict[str, Any]]:
    """Fetch live remote internships & early-career roles from Remotive."""
    jobs: List[Dict[str, Any]] = []
    seen_ids = set()
    for url in (
        "https://remotive.com/api/remote-jobs?search=intern&limit=25",
        "https://remotive.com/api/remote-jobs?limit=40",
    ):
        try:
            data = _fetch_json(url)
            for j in data.get("jobs", []):
                jid = j.get("id")
                if jid not in seen_ids:
                    seen_ids.add(jid)
                    jobs.append(j)
        except Exception:
            pass

    results: List[Dict[str, Any]] = []
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for job in jobs:
        title = (job.get("title") or "").strip()
        company = (job.get("company_name") or "").strip()
        desc = _strip_html(job.get("description") or "")
        if not title or not company:
            continue
        # Exclude clearly senior/director/principal roles
        if re.search(r"\b(senior|sr\.|staff|principal|director|vp|head of|lead|manager)\b", title, re.I) and not _INTERN_WORDS.search(title):
            continue

        req_c, pref_c, kws = _extract_posting_competencies(title, desc)
        salary = (job.get("salary") or "").strip() or "Not Disclosed"
        results.append({
            "id": f"LIVE-REM-{job.get('id')}",
            "title": title,
            "company": company,
            "org_type": "Company",
            "location": job.get("candidate_required_location") or "Remote (Global)",
            "work_mode": "Remote",
            "domain": _infer_domain(title, desc),
            "duration": "Flexible / See Posting",
            "stipend": salary,
            "min_year": 2,
            "min_gpa": None,
            "eligible_programs": [
                "BSc Computer Science",
                "BSc Information Technology",
                "BSc Software Engineering",
                "BSc Data Science",
                "BSc Artificial Intelligence",
                "BBA Management Information Systems",
                "BBA Marketing",
                "BBA Banking & Finance",
                "BBA Human Resource Management",
                "BA Journalism & Mass Communication",
            ],
            "description": desc[:420] + ("…" if len(desc) > 420 else ""),
            "keywords": kws,
            "required_competencies": req_c,
            "preferred_competencies": pref_c,
            "source": "Live Feed (Remotive)",
            "source_url": job.get("url") or "",
            "fetched_at": now_iso,
        })
        if len(results) >= limit:
            break
    return results


def fetch_jobicy_jobs(limit: int = 14) -> List[Dict[str, Any]]:
    """Fetch live remote early-career & internship roles across faculties from Jobicy."""
    data = _fetch_json("https://jobicy.com/api/v2/remote-jobs?count=50")
    jobs = data.get("jobs", [])
    results: List[Dict[str, Any]] = []
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for job in jobs:
        title = html.unescape((job.get("jobTitle") or "").strip())
        company = html.unescape((job.get("companyName") or "").strip())
        desc = _strip_html(job.get("jobExcerpt") or job.get("jobDescription") or "")
        if not title or not company:
            continue
        if re.search(r"\b(senior|sr\.|staff|principal|director|vp|head of|chief|lead)\b", title, re.I) and not _INTERN_WORDS.search(title):
            continue

        req_c, pref_c, kws = _extract_posting_competencies(title, desc)
        geo = html.unescape((job.get("jobGeo") or "Remote (Global)").strip())
        results.append({
            "id": f"LIVE-JBC-{job.get('id')}",
            "title": title,
            "company": company,
            "org_type": "Company",
            "location": geo if "remote" in geo.lower() else f"Remote ({geo})",
            "work_mode": "Remote",
            "domain": _infer_domain(title, desc),
            "duration": "Flexible / See Posting",
            "stipend": "Not Disclosed",
            "min_year": 2,
            "min_gpa": None,
            "eligible_programs": [
                "BSc Computer Science",
                "BSc Information Technology",
                "BSc Software Engineering",
                "BSc Data Science",
                "BSc Artificial Intelligence",
                "BBA Management Information Systems",
                "BBA Marketing",
                "BBA Banking & Finance",
                "BBA Accounting",
                "BBA Human Resource Management",
                "BA Journalism & Mass Communication",
                "BA Advertising & Public Relations",
            ],
            "description": desc[:420] + ("…" if len(desc) > 420 else ""),
            "keywords": kws,
            "required_competencies": req_c,
            "preferred_competencies": pref_c,
            "source": "Live Feed (Jobicy)",
            "source_url": job.get("url") or "",
            "fetched_at": now_iso,
        })
        if len(results) >= limit:
            break
    return results


def fetch_arbeitnow_jobs(limit: int = 6) -> List[Dict[str, Any]]:
    """Fetch live internship & junior tech roles from Arbeitnow public job board API."""
    data = _fetch_json("https://www.arbeitnow.com/api/job-board-api")
    jobs = data.get("data", [])
    results: List[Dict[str, Any]] = []
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for job in jobs:
        title = (job.get("title") or "").strip()
        company = (job.get("company_name") or "").strip()
        desc = _strip_html(job.get("description") or "")
        if not title or not company:
            continue
        if not _INTERN_WORDS.search(title):
            continue

        req_c, pref_c, kws = _extract_posting_competencies(title, desc)
        work_mode = "Remote" if job.get("remote") else "On-site"
        location = job.get("location") or "International"
        desc_lower = desc.lower()
        has_full_sponsorship = (
            any(k in desc_lower for k in ("relocation", "flight", "travel expenses", "airfare"))
            and any(k in desc_lower for k in ("accommodation", "housing", "living space", "lodging"))
            and any(k in desc_lower for k in ("allowance", "stipend", "meals", "food"))
        )
        # International mobility policy: outside Ghana, only include Remote or Fully Sponsored on-site roles
        if work_mode != "Remote" and "ghana" not in location.lower() and not has_full_sponsorship:
            continue

        slug = re.sub(r"[^A-Za-z0-9]", "", str(job.get("slug") or ""))[:10].upper() or str(len(results) + 1)
        results.append({
            "id": f"LIVE-ARB-{slug}",
            "title": title,
            "company": company,
            "org_type": "Company",
            "location": location,
            "work_mode": work_mode,
            "domain": _infer_domain(title, desc),
            "duration": "3-6 Months",
            "stipend": "Not Disclosed",
            "sponsorship_package": {
                "full_travel": True,
                "transport": True,
                "food_allowance": True,
                "living_space": True,
                "monthly_allowance": True,
                "summary": "Full travel, accommodation, food & allowance noted in posting",
            } if has_full_sponsorship else None,
            "min_year": 2,
            "min_gpa": None,
            "eligible_programs": [
                "BSc Computer Science",
                "BSc Information Technology",
                "BSc Software Engineering",
                "BSc Computer Engineering",
                "BBA Management Information Systems",
            ],
            "description": desc[:420] + ("…" if len(desc) > 420 else ""),
            "keywords": kws,
            "required_competencies": req_c,
            "preferred_competencies": pref_c,
            "source": "Live Feed (Arbeitnow)",
            "source_url": job.get("url") or "",
            "fetched_at": now_iso,
        })
        if len(results) >= limit:
            break
    return results


def fetch_live_internships(limit: int = 30) -> Dict[str, Any]:
    """
    Attempt to fetch live internship postings from public APIs.
    Returns {internships, sources_queried, errors, fetched_at}.
    """
    collected: List[Dict[str, Any]] = []
    errors: List[str] = []
    sources_ok: List[str] = []

    for name, fn, lim in (
        ("Remotive", fetch_remotive_jobs, max(6, limit // 3 + 2)),
        ("Jobicy", fetch_jobicy_jobs, max(6, limit // 3 + 4)),
        ("Arbeitnow", fetch_arbeitnow_jobs, max(6, limit // 3)),
    ):
        try:
            items = fn(limit=lim)
            if items:
                collected.extend(items)
                sources_ok.append(f"{name} ({len(items)})")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            errors.append(f"{name}: {exc}")

    return {
        "internships": collected[:limit],
        "sources_ok": sources_ok,
        "errors": errors,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }
