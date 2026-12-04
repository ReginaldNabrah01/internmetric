"""
CV ingestion and evidence extraction module.

Pipeline
--------
1. Text extraction  : PDF (pypdf, with a built-in fallback), DOCX (Office Open
                      XML via zipfile), or plain text.
2. Normalisation    : bullet/whitespace clean-up and line segmentation.
3. Sectioning       : detection of common CV headings (Education, Experience,
                      Projects, Skills, Certifications, Leadership, ...).
4. Field extraction : name, contact details, programme, year of study, GPA,
                      coursework, career interests and project summary.
5. Evidence mining  : a transparent keyword lexicon maps CV phrases to the 11
                      technical and 8 NACE competencies. Each suggested level
                      is backed by quoted evidence snippets and the CV section
                      in which the evidence was found.

Design notes (aligned with Chapter 2 of the thesis)
---------------------------------------------------
* The extractor is rule-based and fully explainable; it is not a trained
  prediction model and its levels are *suggestions* the student must review.
* A competency with no CV evidence is left at level 0 ("No Evidence /
  Unassessed"). Absence from a CV is never treated as proof of a deficit.
* The original file is processed in memory and is not persisted.
"""

from __future__ import annotations

import io
import os
import re
import zipfile
import zlib
from datetime import date
from typing import Any, Dict, List, Optional, Tuple
from xml.etree import ElementTree as ET

from engine.competencies import COMPETENCY_BY_CODE, NACE_CODES, TECHNICAL_CODES

try:  # Optional high-quality PDF backend
    from pypdf import PdfReader  # type: ignore
except Exception:  # pragma: no cover - depends on environment
    PdfReader = None

MAX_CV_BYTES = 5 * 1024 * 1024
SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".txt")


class CVParseError(Exception):
    """Raised when a CV cannot be read or contains no usable text."""


# ---------------------------------------------------------------------------
# 1. Text extraction
# ---------------------------------------------------------------------------

def extract_text(filename: str, data: bytes) -> Tuple[str, str, List[str]]:
    """Return (text, extraction_method, warnings) for an uploaded CV file."""
    if not data:
        raise CVParseError("The uploaded file is empty.")
    if len(data) > MAX_CV_BYTES:
        raise CVParseError("The file is larger than 5 MB. Please upload a smaller CV.")

    ext = os.path.splitext((filename or "").lower())[1]
    warnings: List[str] = []

    if ext == ".pdf" or data[:5] == b"%PDF-":
        text, method, warnings = _extract_pdf(data)
    elif ext == ".docx":
        text, method = _extract_docx(data), "docx-xml"
    elif ext == ".txt":
        text, method = data.decode("utf-8", errors="replace"), "plain-text"
    elif ext == ".doc":
        raise CVParseError("Legacy .doc files are not supported. Please save your CV as PDF or DOCX.")
    else:
        raise CVParseError("Unsupported file type. Please upload a PDF, DOCX or TXT file.")

    text = _normalise(text)
    if len(re.sub(r"\s", "", text)) < 40:
        raise CVParseError(
            "We could not read enough text from this file. If it is a scanned image, "
            "please upload a text-based PDF or a DOCX version of your CV."
        )
    return text, method, warnings


def _extract_docx(data: bytes) -> str:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            xml_bytes = zf.read("word/document.xml")
    except (zipfile.BadZipFile, KeyError) as exc:
        raise CVParseError("This DOCX file appears to be damaged or is not a Word document.") from exc

    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    root = ET.fromstring(xml_bytes)
    lines: List[str] = []
    for para in root.iter(f"{ns}p"):
        parts: List[str] = []
        for node in para.iter():
            if node.tag == f"{ns}t" and node.text:
                parts.append(node.text)
            elif node.tag == f"{ns}tab":
                parts.append("\t")
            elif node.tag in (f"{ns}br", f"{ns}cr"):
                parts.append("\n")
        lines.append("".join(parts))
    return "\n".join(lines)


def _extract_pdf(data: bytes) -> Tuple[str, str, List[str]]:
    warnings: List[str] = []
    if PdfReader is not None:
        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                try:
                    reader.decrypt("")
                except Exception as exc:
                    raise CVParseError("This PDF is password-protected. Please upload an unprotected copy.") from exc
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages), "pypdf", warnings
        except CVParseError:
            raise
        except Exception:
            warnings.append("The primary PDF reader failed; a basic text extractor was used instead.")
    else:
        warnings.append(
            "Basic PDF extraction was used (pypdf not installed). For best results install "
            "requirements or upload a DOCX version."
        )
    return _fallback_pdf_text(data), "basic-pdf", warnings


_PDF_LITERAL = re.compile(rb"\((?:\\.|[^\\)])*\)", re.S)


def _fallback_pdf_text(data: bytes) -> str:
    """Very small PDF text extractor for simple, uncompressed or Flate streams."""
    lines: List[str] = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        raw = match.group(1)
        try:
            content = zlib.decompress(raw)
        except Exception:
            content = raw
        if b"BT" not in content:
            continue
        for block in re.finditer(rb"BT(.*?)ET", content, re.S):
            pieces = [_unescape_pdf_literal(m.group(0)[1:-1]) for m in _PDF_LITERAL.finditer(block.group(1))]
            text = "".join(pieces).strip()
            if text:
                lines.append(text)
    return "\n".join(lines)


def _unescape_pdf_literal(raw: bytes) -> str:
    out = bytearray()
    i = 0
    escapes = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("b"): 8, ord("f"): 12}
    while i < len(raw):
        ch = raw[i]
        if ch == 0x5C and i + 1 < len(raw):  # backslash
            nxt = raw[i + 1]
            if nxt in escapes:
                out.append(escapes[nxt])
                i += 2
            elif 0x30 <= nxt <= 0x37:
                octal = raw[i + 1:i + 4]
                digits = re.match(rb"[0-7]{1,3}", octal).group(0)
                out.append(int(digits, 8) & 0xFF)
                i += 1 + len(digits)
            else:
                out.append(nxt)
                i += 2
        else:
            out.append(ch)
            i += 1
    return out.decode("latin-1", errors="replace")


def _normalise(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    text = re.sub(r"[\u2022\u25aa\u25cf\u25e6\u2023\u2043\u27a2\uf0b7\uf0a7]", "- ", text)
    text = re.sub(r"[ \t]+", " ", text)
    lines = [ln.strip() for ln in text.split("\n")]
    cleaned: List[str] = []
    for ln in lines:
        if ln or (cleaned and cleaned[-1]):
            cleaned.append(ln)
    return "\n".join(cleaned).strip()


# ---------------------------------------------------------------------------
# 2. Sectioning
# ---------------------------------------------------------------------------

SECTION_PATTERNS: List[Tuple[str, str]] = [
    ("summary", r"(professional\s+|personal\s+|career\s+)?(summary|profile|objective|about\s+me|statement)"),
    ("education", r"(education(al)?(\s+background)?|academic\s+(background|qualifications?|history))"),
    ("leadership", r"(leadership(\s+(experience|roles?|&\s*activities))?|extra[\s-]?curricular(\s+activities)?|activities|volunteer(ing)?(\s+experience)?|community\s+(service|involvement))"),
    ("experience", r"((work|professional|relevant|industry|internship)\s+)?(experience|employment(\s+history)?|work\s+history|internships?|industrial\s+attachment)"),
    ("projects", r"((academic|personal|key|selected|technical)\s+)?projects?"),
    ("skills", r"((technical|core|key|soft|computer|professional)\s+)?(skills(\s*(&|and)\s*(tools|technologies|competencies|interests))?|competenc(ies|e)|technologies|tools(\s*(&|and)\s*technologies)?)"),
    ("certifications", r"(certifications?|certificates?|licen[cs]es(\s*(&|and)\s*certifications)?|courses|training|awards?(\s*(&|and)\s*(honou?rs|achievements|certifications))?|achievements|honou?rs)"),
    ("interests", r"(interests|hobbies(\s*(&|and)\s*interests)?)"),
    ("references", r"(references|referees)"),
]
_SECTION_RES = [(name, re.compile(rf"^{pat}$", re.I)) for name, pat in SECTION_PATTERNS]

SECTION_LABELS = {
    "header": "Header",
    "summary": "Summary",
    "education": "Education",
    "experience": "Experience",
    "projects": "Projects",
    "skills": "Skills",
    "certifications": "Certifications & Awards",
    "leadership": "Leadership & Activities",
    "interests": "Interests",
    "references": "References",
}


def _match_heading(line: str) -> Tuple[Optional[str], str]:
    """Return (section_name, inline_remainder) if the line is a heading."""
    candidate = line.strip().strip("-:|#*").strip()
    if not candidate or len(candidate) > 45:
        candidate_ok = False
    else:
        candidate_ok = True
    if candidate_ok:
        for name, rx in _SECTION_RES:
            if rx.match(candidate):
                return name, ""
    if ":" in line:
        left, right = line.split(":", 1)
        left = left.strip().strip("-|#*").strip()
        if 0 < len(left) <= 32:
            for name, rx in _SECTION_RES:
                if rx.match(left):
                    return name, right.strip()
    return None, ""


def split_sections(text: str) -> Dict[str, str]:
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"
    applied = {"experience", "projects", "leadership"}
    for line in text.split("\n"):
        heading, remainder = _match_heading(line)
        if heading and remainder:
            # Inline "Label: content" line, e.g. "Technologies: React, Node.js".
            if current in applied:
                sections[current].append(line)  # keep inside the project/role it describes
            else:
                sections.setdefault(heading, []).append(remainder)
                if current == "header":
                    current = heading
            continue
        if heading:
            current = heading
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items() if "\n".join(v).strip()}


# ---------------------------------------------------------------------------
# 3. Field extraction
# ---------------------------------------------------------------------------

# (canonical programme, case-insensitive phrase, optional case-sensitive acronym)
PROGRAM_PATTERNS: List[Tuple[str, str, Optional[str]]] = [
    ("BBA Management Information Systems", r"management\s+information\s+systems?", r"\bMIS\b"),
    ("BSc Computer Engineering", r"computer\s+engineering", None),
    ("BSc Electrical & Electronics Engineering", r"electrical\s*(?:&|and)?\s*electronics?\s+engineering", r"\bEEE\b"),
    ("BSc Mechanical Engineering", r"mechanical\s+engineering", None),
    ("BSc Biomedical Engineering", r"biomedical\s+engineering", None),
    ("BSc Industrial & Systems Engineering", r"industrial\s*(?:&|and)?\s*systems?\s+engineering", None),
    ("BSc Software Engineering", r"software\s+engineering", None),
    ("BSc Cybersecurity", r"cyber\s*security", None),
    ("BSc Artificial Intelligence", r"artificial\s+intelligence", None),
    ("BSc Data Science", r"data\s+science", None),
    ("BSc Information Technology", r"information\s+technology", None),
    ("BSc Computer Science", r"computer\s+science", None),
    ("BBA Banking & Finance", r"banking\s*(?:&|and)\s*finance", None),
    ("BBA Accounting", r"\baccounting\b", None),
    ("BBA Marketing", r"\bmarketing\b", None),
    ("BBA Human Resource Management", r"human\s+resource\s+management", r"\bHRM\b"),
    ("BBA Entrepreneurship", r"\bentrepreneurship\b", None),
    ("BA Journalism & Mass Communication", r"journalism|mass\s+communication", None),
    ("BA Advertising & Public Relations", r"advertising|public\s+relations", None),
    ("BA Communication Design", r"communication\s+design", None),
    ("BBA Business Administration", r"business\s+administration", r"\bBBA\b"),
]
_DEGREE_LINE = re.compile(r"\b(b\.?\s?sc|bachelor|bba|b\.?\s?a\b|b\.?\s?eng|degree|programme|program|major|undergraduate)", re.I)

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"(?:\+?233|\b0)[\s-]?\d{2}[\s-]?\d{3}[\s-]?\d{4}\b|\+\d{1,3}[\s-]?\d{2,4}[\s-]?\d{3}[\s-]?\d{3,4}")
_LINK = re.compile(r"(?:https?://)?(?:www\.)?(?:linkedin\.com/in/[\w-]+|github\.com/[\w-]+)/?", re.I)
_NON_NAME_WORDS = {"curriculum", "vitae", "resume", "résumé", "cv", "profile", "contact", "email", "phone", "address"}


def _extract_name(header: str, full_text: str) -> Optional[str]:
    candidates = (header or full_text).split("\n")[:8]
    for line in candidates:
        clean = re.split(r"[|,•·]", line.strip().strip("|-").strip())[0].strip()
        if not clean or any(ch.isdigit() for ch in clean) or "@" in clean or "http" in clean.lower():
            continue
        tokens = clean.split()
        if not 2 <= len(tokens) <= 5:
            continue
        if any(t.lower().strip(".") in _NON_NAME_WORDS for t in tokens):
            continue
        if not all(re.fullmatch(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'.-]*", t) for t in tokens):
            continue
        if _match_heading(clean)[0]:
            continue
        return clean.title() if clean.isupper() else clean
    return None


def _extract_program(sections: Dict[str, str], text: str) -> Optional[str]:
    education = sections.get("education", "")
    search_spaces = []
    degree_lines = [ln for ln in (education or text).split("\n") if _DEGREE_LINE.search(ln)]
    search_spaces.append("\n".join(degree_lines))
    search_spaces.append(education)
    search_spaces.append(text[:1500])
    for space in search_spaces:
        if not space:
            continue
        found: Dict[str, int] = {}
        for program, phrase, acronym in PROGRAM_PATTERNS:
            positions = [m.start() for m in re.finditer(phrase, space, re.I)]
            if acronym:
                positions += [m.start() for m in re.finditer(acronym, space)]
            if positions:
                found[program] = min(positions)
        if "BBA Management Information Systems" in found:
            found.pop("BBA Business Administration", None)  # "BBA MIS" is the MIS programme
        if found:
            return min(found, key=found.get)
    return None


_WORD_YEARS = {"first": 1, "1st": 1, "second": 2, "2nd": 2, "third": 3, "3rd": 3, "fourth": 4, "4th": 4, "final": 4}


def _academic_end_year(today: date) -> int:
    return today.year + 1 if today.month >= 8 else today.year


def _extract_year_of_study(sections: Dict[str, str], text: str, today: date) -> Tuple[Optional[int], Optional[str]]:
    education = sections.get("education", "") or text
    m = re.search(r"\blevel\s*([1-4])00\b", text, re.I)
    if m:
        return int(m.group(1)), f"Level {m.group(1)}00"
    m = re.search(r"\b(?:year|yr)\s*([1-4])\b", education, re.I)
    if m:
        return int(m.group(1)), m.group(0)
    m = re.search(r"\b(first|second|third|fourth|final|1st|2nd|3rd|4th)[\s-]+year\b", education, re.I)
    if m:
        return _WORD_YEARS[m.group(1).lower()], m.group(0)

    end_year = _academic_end_year(today)
    m = re.search(r"(expected\s+(?:graduation|completion)|graduat\w*|class\s+of|completion)\D{0,25}(20\d{2})", education, re.I)
    if m:
        grad = int(m.group(2))
        return max(1, min(4, 4 - (grad - end_year))), m.group(0)
    for line in education.split("\n"):
        if not _DEGREE_LINE.search(line) and "university" not in line.lower():
            continue
        rng = re.search(r"(20\d{2})\s*[-–—to]+\s*(20\d{2}|present|current|date|now)", line, re.I)
        if rng:
            start = int(rng.group(1))
            end_token = rng.group(2).lower()
            if end_token.isdigit():
                return max(1, min(4, 4 - (int(end_token) - end_year))), rng.group(0)
            return max(1, min(4, end_year - start)), rng.group(0)
    # Look for a range on the line following a degree line
    lines = education.split("\n")
    for i, line in enumerate(lines):
        if _DEGREE_LINE.search(line) and i + 1 < len(lines):
            rng = re.search(r"(20\d{2})\s*[-–—to]+\s*(20\d{2}|present|current|date|now)", lines[i + 1], re.I)
            if rng:
                start = int(rng.group(1))
                end_token = rng.group(2).lower()
                if end_token.isdigit():
                    return max(1, min(4, 4 - (int(end_token) - end_year))), rng.group(0)
                return max(1, min(4, end_year - start)), rng.group(0)
    return None, None


def _extract_gpa(text: str) -> Tuple[Optional[float], Optional[str]]:
    patterns = [
        r"\b(?:c\.?\s?gpa|cumulative\s+gpa|gpa|grade\s+point\s+average)\b\s*(?:of|:|-|–|=)?\s*([0-5](?:\.\d{1,2})?)\s*(?:/\s*([45](?:\.0+)?))?",
        r"\b([0-5]\.\d{1,2})\s*/\s*([45](?:\.0+)?)\s*(?:c?gpa)?",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.I)
        if m:
            value = float(m.group(1))
            scale = float(m.group(2)) if m.group(2) else 4.0
            if value > scale:
                continue
            if scale == 5.0:
                value = value * 0.8
            return round(min(4.0, value), 2), m.group(0).strip()
    return None, None


def _extract_coursework(text: str) -> str:
    lines = text.split("\n")
    for i, line in enumerate(lines):
        m = re.search(r"(relevant\s+)?(course\s*work|courses\s+taken|key\s+modules|relevant\s+courses|modules)\s*[:\-–]\s*(.*)", line, re.I)
        if m:
            content = m.group(3).strip()
            if not content and i + 1 < len(lines):
                content = lines[i + 1].strip()
            return content.strip("- ")[:300]
    return ""


def _first_sentences(block: str, limit: int) -> str:
    flat = re.sub(r"\s+", " ", block.replace("- ", " ")).strip()
    if len(flat) <= limit:
        return flat
    cut = flat[:limit]
    stop = max(cut.rfind(". "), cut.rfind("; "))
    return (cut[: stop + 1] if stop > limit * 0.5 else cut.rsplit(" ", 1)[0] + "…").strip()


# ---------------------------------------------------------------------------
# 4. Competency evidence lexicon
# ---------------------------------------------------------------------------
# Terms are matched case-insensitively on word boundaries. A "cs:" prefix
# forces case-sensitive matching (for ambiguous short words); a trailing "*"
# matches a word prefix (e.g. "collaborat*").

TECH_LEXICON: Dict[str, List[str]] = {
    "tech_python": ["Python", "Django", "Flask", "FastAPI", "NumPy", "Pandas", "Jupyter"],
    "tech_web_dev": ["HTML", "HTML5", "CSS", "CSS3", "JavaScript", "TypeScript", "React", "React.js", "ReactJS",
                     "Next.js", "Vue", "Vue.js", "Angular", "Node.js", "NodeJS", "Express.js", "Tailwind",
                     "Bootstrap", "PHP", "Laravel", "WordPress", "web development", "frontend", "front-end",
                     "full-stack", "full stack"],
    "tech_sql_databases": ["SQL", "MySQL", "PostgreSQL", "Postgres", "SQLite", "Oracle", "SQL Server", "MongoDB",
                           "NoSQL", "database design", "database management", "databases", "Firestore"],
    "tech_data_analytics": ["data analysis", "data analytics", "data visualization", "data visualisation",
                            "Power BI", "Tableau", "cs:Excel", "Pandas", "Matplotlib", "Seaborn", "statistics",
                            "statistical analysis", "dashboard", "dashboards", "SPSS", "Looker", "data cleaning"],
    "tech_machine_learning": ["machine learning", "deep learning", "TensorFlow", "PyTorch", "Keras", "scikit-learn",
                              "sklearn", "NLP", "natural language processing", "computer vision", "neural network",
                              "neural networks", "artificial intelligence", "cs:AI", "OpenCV", "Hugging Face",
                              "LLM", "LLMs", "predictive model", "predictive modelling", "classification model"],
    "tech_software_eng": ["Git", "GitHub", "GitLab", "Bitbucket", "version control", "unit testing", "unit tests",
                          "pytest", "JUnit", "Agile", "Scrum", "object-oriented", "OOP", "design patterns", "Java",
                          "C++", "C#", "software development", "code review", "data structures", "algorithms",
                          "test-driven"],
    "tech_cloud_devops": ["AWS", "Amazon Web Services", "Azure", "GCP", "Google Cloud", "Docker", "Kubernetes",
                          "Linux", "Ubuntu", "Bash", "shell scripting", "CI/CD", "Jenkins", "GitHub Actions",
                          "DevOps", "Terraform", "Heroku", "Vercel", "Netlify", "cloud computing", "Nginx"],
    "tech_cybersecurity": ["cybersecurity", "cyber security", "information security", "network security",
                           "ethical hacking", "penetration testing", "Wireshark", "Nmap", "Kali", "firewall",
                           "firewalls", "vulnerability", "CCNA", "Cisco", "TCP/IP", "computer networks",
                           "network administration", "Security+", "SIEM"],
    "tech_ui_ux": ["Figma", "Adobe XD", "wireframe", "wireframes", "wireframing", "prototyping", "user research",
                   "usability", "UI/UX", "cs:UX", "UI design", "user interface", "user experience", "Canva",
                   "Photoshop", "Illustrator", "design thinking"],
    "tech_mobile_dev": ["Flutter", "cs:Dart", "React Native", "Android", "Android Studio", "Kotlin", "cs:Swift",
                        "SwiftUI", "cs:iOS", "mobile app", "mobile apps", "mobile application", "mobile development",
                        "Ionic", "Xamarin"],
    "tech_business_analysis": ["business analysis", "business analyst", "requirements gathering",
                               "requirements analysis", "requirements elicitation", "stakeholder", "stakeholders",
                               "process mapping", "process modelling", "process modeling", "BPMN", "UML",
                               "user stories", "KPI", "KPIs", "Jira", "systems analysis", "feasibility study",
                               "gap analysis", "ERP", "cs:SAP"],
    "dom_engineering_cad": ["AutoCAD", "SolidWorks", "MATLAB", "Simulink", "PCB", "Arduino", "circuit design",
                            "embedded systems", "thermodynamics", "biomedical", "instrumentation", "CAD",
                            "ANSYS", "robotics", "mechanical design", "electrical engineering"],
    "dom_finance_accounting": ["accounting", "financial analysis", "financial modeling", "auditing", "bookkeeping",
                               "QuickBooks", "IFRS", "taxation", "corporate finance", "budgeting", "valuation",
                               "balance sheet", "banking", "investment", "financial reporting"],
    "dom_marketing_comms": ["digital marketing", "social media", "public relations", "copywriting", "journalism",
                            "SEO", "content creation", "brand strategy", "advertising", "media production",
                            "Adobe Premiere", "press release", "campaign", "storytelling"],
    "dom_hr_operations": ["human resources", "recruitment", "onboarding", "talent acquisition", "project management",
                          "operations management", "supply chain", "procurement", "scheduling", "employee relations",
                          "logistics", "event planning"],
}

NACE_LEXICON: Dict[str, List[str]] = {
    "nace_career_self_dev": ["certification", "certifications", "certified", "certificate", "online course",
                             "Coursera", "Udemy", "edX", "workshop", "workshops", "bootcamp", "self-taught",
                             "hackathon", "conference", "professional development", "ALX", "seminar",
                             "continuous learning", "Google Developer"],
    "nace_communication": ["presented", "presentation", "presentations", "public speaking", "communicat*",
                           "documentation", "documented", "wrote", "technical writing", "reports", "blog",
                           "articles", "debate", "customer service", "liaised", "negotiat*"],
    "nace_critical_thinking": ["problem solving", "problem-solving", "solved", "troubleshoot*", "debugged",
                               "debugging", "optimi*", "analysed", "analyzed", "analytical", "research",
                               "evaluated", "diagnos*", "critical thinking", "improved"],
    "nace_equity_inclusion": ["diversity", "inclusion", "inclusive", "equity", "accessibility", "accessible",
                              "multicultural", "cross-cultural", "volunteer*", "community", "outreach",
                              "tutored", "tutor", "tutoring", "underserved", "girls in ICT", "gender"],
    "nace_leadership": ["led", "leader", "leadership", "president", "vice president", "captain", "head of",
                        "coordinat*", "organised", "organized", "managed", "supervised", "founder", "co-founder",
                        "chairperson", "prefect", "team lead", "spearheaded", "directed", "mentored",
                        "treasurer", "secretary"],
    "nace_professionalism": ["internship", "intern", "industrial attachment", "attachment", "national service",
                             "punctual*", "deadline", "deadlines", "work ethic", "reliab*", "accountab*",
                             "confidential*", "professionalism", "time management", "code of conduct"],
    "nace_teamwork": ["team", "teams", "teamwork", "collaborat*", "group project", "cross-functional",
                      "worked with", "partnered", "pair programming", "co-authored", "squad"],
    "nace_technology": ["Microsoft Office", "MS Office", "Google Workspace", "Microsoft 365", "Notion", "Trello",
                        "Slack"],
}

APPLIED_SECTIONS = {"experience", "projects", "leadership"}
_LOW_MODIFIERS = re.compile(r"\b(basic|beginner|familiar|elementary|introductory|novice)\b", re.I)
_HIGH_MODIFIERS = re.compile(r"\b(advanced|expert|proficient|strong|extensive|fluent)\b", re.I)


def _compile_term(term: str) -> Tuple[str, "re.Pattern[str]"]:
    flags = re.I
    if term.startswith("cs:"):
        term = term[3:]
        flags = 0
    display = term.rstrip("*")
    if term.endswith("*"):
        body = re.escape(term[:-1]) + r"[A-Za-z]*"
    else:
        body = re.escape(term)
    body = body.replace(r"\ ", r"[\s-]+")
    return display, re.compile(rf"(?<![A-Za-z0-9]){body}(?![A-Za-z0-9+#])", flags)


_TECH_RX = {code: [_compile_term(t) for t in terms] for code, terms in TECH_LEXICON.items()}
_NACE_RX = {code: [_compile_term(t) for t in terms] for code, terms in NACE_LEXICON.items()}


def _line_index(sections: Dict[str, str]) -> List[Tuple[str, str]]:
    rows: List[Tuple[str, str]] = []
    for sec, body in sections.items():
        if sec == "references":
            continue  # never mine referees' details as student evidence
        for line in body.split("\n"):
            if line.strip():
                rows.append((sec, line.strip()))
    return rows


def _snippet(line: str, start: int, end: int, width: int = 150) -> str:
    if len(line) <= width:
        return line.strip("- ").strip()
    left = max(0, start - width // 2)
    right = min(len(line), left + width)
    snippet = line[left:right].strip()
    return ("…" if left > 0 else "") + snippet + ("…" if right < len(line) else "")


def _find_hits(rows: List[Tuple[str, str]], patterns: List[Tuple[str, "re.Pattern[str]"]]) -> List[Dict[str, Any]]:
    hits: List[Dict[str, Any]] = []
    for sec, line in rows:
        for display, rx in patterns:
            for m in rx.finditer(line):
                window = line[max(0, m.start() - 20): m.end() + 28]
                hits.append({
                    "term": display,
                    "section": sec,
                    "line": line,
                    "snippet": _snippet(line, m.start(), m.end()),
                    "low": bool(_LOW_MODIFIERS.search(window)),
                    "high": bool(_HIGH_MODIFIERS.search(window)),
                })
                break  # one hit per term per line is enough
    return hits


def _technical_level(hits: List[Dict[str, Any]]) -> int:
    if not hits:
        return 0
    sections = {h["section"] for h in hits}
    terms = {h["term"].lower() for h in hits}
    applied = sections & APPLIED_SECTIONS
    if "experience" in sections and ("projects" in sections or len(terms) >= 3):
        level = 4
    elif applied:
        level = 3
    else:
        level = 2
    if level == 2 and any(h["high"] for h in hits):
        level = 3
    if all(h["low"] for h in hits):
        level = min(level, 1 if not applied else 2)
    return level


def _nace_level(hits: List[Dict[str, Any]]) -> int:
    lines = {h["line"] for h in hits}
    sections = {h["section"] for h in hits}
    n = len(lines)
    if n == 0:
        return 0
    if n == 1:
        return 2
    if n >= 4 and len(sections) >= 2:
        return 4
    return 3


def _dedupe_evidence(hits: List[Dict[str, Any]], limit: int = 4) -> List[Dict[str, str]]:
    seen = set()
    out: List[Dict[str, str]] = []
    priority = {"experience": 0, "projects": 1, "leadership": 2, "certifications": 3, "skills": 4}
    for h in sorted(hits, key=lambda x: priority.get(x["section"], 5)):
        key = h["snippet"].lower()
        if key in seen:
            continue
        seen.add(key)
        out.append({"text": h["snippet"], "section": SECTION_LABELS.get(h["section"], h["section"].title()), "term": h["term"]})
        if len(out) >= limit:
            break
    return out


def mine_competencies(sections: Dict[str, str]) -> Tuple[Dict[str, int], Dict[str, List[Dict[str, str]]], List[str]]:
    rows = _line_index(sections)
    competencies: Dict[str, int] = {}
    evidence: Dict[str, List[Dict[str, str]]] = {}
    detected_terms: List[str] = []

    for code in TECHNICAL_CODES:
        hits = _find_hits(rows, _TECH_RX[code])
        level = _technical_level(hits)
        if level:
            competencies[code] = level
            evidence[code] = _dedupe_evidence(hits)
            for h in hits:
                if h["term"] not in detected_terms:
                    detected_terms.append(h["term"])

    for code in NACE_CODES:
        hits = _find_hits(rows, _NACE_RX[code])
        if code == "nace_technology":
            distinct_tools = len({t.lower() for t in detected_terms}) + len({h["term"].lower() for h in hits})
            if distinct_tools >= 15:
                level = 4
            elif distinct_tools >= 8:
                level = 3
            elif distinct_tools >= 3:
                level = 2
            elif distinct_tools == 1:
                level = 1
            else:
                level = 0
            if level:
                tool_list = ", ".join((detected_terms + [h["term"] for h in hits])[:10])
                ev = [{"text": f"{distinct_tools} distinct tools/technologies identified: {tool_list}", "section": "Whole CV", "term": "tools"}]
                ev.extend(_dedupe_evidence(hits, limit=2))
                competencies[code] = level
                evidence[code] = ev
            continue
        level = _nace_level(hits)
        if level:
            competencies[code] = level
            evidence[code] = _dedupe_evidence(hits)

    return competencies, evidence, detected_terms


# ---------------------------------------------------------------------------
# 5. Public API
# ---------------------------------------------------------------------------

def parse_cv_text(text: str, today: Optional[date] = None) -> Dict[str, Any]:
    """Convert normalised CV text into a reviewable student profile draft."""
    today = today or date.today()
    text = _normalise(text)
    sections = split_sections(text)

    name = _extract_name(sections.get("header", ""), text)
    program = _extract_program(sections, text)
    year, year_src = _extract_year_of_study(sections, text, today)
    gpa, gpa_src = _extract_gpa(text)
    coursework = _extract_coursework(text)
    summary = sections.get("summary", "")
    interests = _first_sentences(summary, 220) if summary else ""
    projects_block = sections.get("projects") or sections.get("experience") or ""
    projects_summary = _first_sentences(projects_block, 700) if projects_block else ""

    competencies, evidence, detected_terms = mine_competencies(sections)

    email = _EMAIL.search(text)
    phone = _PHONE.search(text)
    links = sorted({m.group(0).rstrip("/") for m in _LINK.finditer(text)})

    detected_fields: List[str] = []
    warnings: List[str] = []
    for field, value in (("name", name), ("program", program), ("year_of_study", year), ("gpa", gpa),
                         ("career_interests", interests), ("coursework", coursework),
                         ("projects_summary", projects_summary)):
        if value not in (None, ""):
            detected_fields.append(field)

    if not program:
        warnings.append("Degree programme not recognised. Please select it manually.")
    if year is None:
        warnings.append("Year of study not found (e.g. 'Level 300' or expected graduation year). Please confirm it.")
    if gpa is None:
        warnings.append("No GPA/CGPA found. Postings with a minimum GPA will be marked Conditional until you add it.")
    if len(sections) <= 2:
        warnings.append("Few CV section headings were detected; evidence may be incomplete. Clear headings such as 'Education', 'Projects' and 'Skills' improve extraction.")

    words = len(re.findall(r"\w+", text))
    total = len(TECHNICAL_CODES) + len(NACE_CODES)

    profile = {
        "name": name or "",
        "program": program or "",
        "year_of_study": year,
        "gpa": gpa,
        "preferred_work_mode": "Any",
        "career_interests": interests,
        "coursework": coursework,
        "projects_summary": projects_summary,
        "extra_skills": detected_terms[:30],
        "competencies": competencies,
        "cv_text": text[:6000],
    }

    return {
        "profile": profile,
        "evidence": evidence,
        "contact": {
            "email": email.group(0) if email else None,
            "phone": phone.group(0).strip() if phone else None,
            "links": links,
        },
        "sections_detected": [SECTION_LABELS.get(s, s.title()) for s in sections if s != "header"],
        "detected_fields": detected_fields,
        "field_sources": {"year_of_study": year_src, "gpa": gpa_src},
        "detected_terms": detected_terms,
        "warnings": warnings,
        "stats": {
            "words": words,
            "characters": len(text),
            "competencies_with_evidence": len(competencies),
            "total_competencies": total,
            "technical_with_evidence": sum(1 for c in competencies if c in TECHNICAL_CODES),
            "nace_with_evidence": sum(1 for c in competencies if c in NACE_CODES),
        },
    }


def parse_cv_file(filename: str, data: bytes, today: Optional[date] = None) -> Dict[str, Any]:
    text, method, extraction_warnings = extract_text(filename, data)
    result = parse_cv_text(text, today=today)
    result["warnings"] = extraction_warnings + result["warnings"]
    result["source"] = {
        "filename": os.path.basename(filename or "cv"),
        "type": os.path.splitext((filename or "").lower())[1].lstrip(".").upper() or "PDF",
        "extraction_method": method,
        "bytes": len(data),
    }
    return result


def competency_label(code: str) -> str:
    comp = COMPETENCY_BY_CODE.get(code)
    return comp.name if comp else code
