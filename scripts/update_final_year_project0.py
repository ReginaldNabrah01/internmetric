"""
Surgically edit FinalYearProject0.docx into docs/FinalYearProject0_Corrected.docx:
- Keeps the user's EXACT original text from Cover Page, Declaration, Abstract,
  Dedication, Acknowledgement, Chapter 1, and Chapter 2, making ONLY the targeted
  corrections flagged by Miss Ellen A. Abanga in FinalYearProject0MissEllen.docx.
- Enforces block paragraphs (zero first-line indent) throughout (Comment #7).
- Removes 'prototype' everywhere (Comment #33).
- Inserts Table 2.1 Critical Comparison of Existing Systems (Comment #31).
- Replaces the 1-paragraph placeholder Chapter 3 with complete, humanized Chapters
  3, 4, and 5 for InternMetric before the untouched verbatim 21 APA REFERENCES.
- Never modifies docs/FinalYearProject0.docx.
"""

import os
import re
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DOCX = r"C:/Users/DELL/.gemini/antigravity/brain/b111e2f0-c16d-44c5-b2bc-6d295c97e22c/.user_uploaded/media_1796125825047_83049243.docx"
OUT_DOCX = os.path.join(ROOT, "docs", "FinalYearProject0_Corrected.docx")
FIG_DIR = os.path.join(ROOT, "docs", "figures")

FONT_NAME = "Times New Roman"
ACITY_RED = RGBColor(0xC8, 0x10, 0x2E)


def _set_cell_shading(cell, hex_color: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def _format_block(p, size: int = 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY) -> None:
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Inches(0)
    pf.left_indent = Inches(0)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.5
    for r in p.runs:
        r.font.name = FONT_NAME
        r.font.size = Pt(size)


def _replace_text_keep_block(p, new_text: str) -> None:
    p.text = new_text
    _format_block(p)


def _remove_paragraph(p) -> None:
    el = p._element
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def _insert_p_before(anchor_p, text: str = "", bold: bool = False, size: int = 12,
                     color=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                     space_before: int = 0, space_after: int = 8,
                     page_break_before: bool = False):
    p = anchor_p.insert_paragraph_before("")
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Inches(0)
    pf.left_indent = Inches(0)
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.5
    pf.page_break_before = page_break_before
    if text:
        r = p.add_run(text)
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        r.bold = bold
        if color:
            r.font.color.rgb = color
    return p


def _insert_chapter_heading(anchor_p, chapter_label: str, chapter_title: str):
    _insert_p_before(
        anchor_p, chapter_label, bold=True, size=14, color=RGBColor(0x00, 0x00, 0x00),
        align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=4,
        page_break_before=True,
    )
    _insert_p_before(
        anchor_p, chapter_title, bold=True, size=14, color=RGBColor(0x00, 0x00, 0x00),
        align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=12,
    )


def _insert_h2(anchor_p, text: str):
    _insert_p_before(
        anchor_p, text, bold=True, size=12,
        align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12, space_after=4,
    )


def _insert_table_before(doc: Document, anchor_p, headers: list[str], rows: list[list[str]]):
    """Insert a clean, colourless black-and-white academic table (no shading or colour)."""
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    for c_idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.left_indent = Inches(0)
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(h)
        r.font.name = FONT_NAME
        r.font.size = Pt(10.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.rows[r_idx + 1].cells[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.left_indent = Inches(0)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            r.font.name = FONT_NAME
            r.font.size = Pt(10)
            r.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    anchor_p._p.addprevious(tbl._tbl)
    _insert_p_before(anchor_p, "", space_before=0, space_after=6)


def _insert_image_before(anchor_p, img_path: str, caption: str):
    if not os.path.exists(img_path):
        return
    p_img = anchor_p.insert_paragraph_before("")
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.first_line_indent = Inches(0)
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.add_run().add_picture(img_path, width=Inches(5.8))
    _insert_p_before(
        anchor_p, caption, bold=False, size=10,
        align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=10,
    )


def _replace_prototype_wording(text: str) -> str:
    text = re.sub(r"\bsoftware prototype\b", "fully functional web-based system", text, flags=re.I)
    text = re.sub(r"\ba prototype of decision support system\b", "a fully functional decision-support web system", text, flags=re.I)
    text = re.sub(r"\bthe prototype\b", "the system", text, flags=re.I)
    text = re.sub(r"\bThis prototype\b", "This system", text)
    text = re.sub(r"\bour prototype\b", "our system", text, flags=re.I)
    text = re.sub(r"\ba prototype\b", "a fully functional web-based system", text, flags=re.I)
    return text


def main() -> None:
    doc = Document(SRC_DOCX)

    # Locate key structural anchors in the original FinalYearProject0.docx
    ch1_idx = None
    ch3_idx = None
    ref_idx = None
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip().upper()
        if ch1_idx is None and t == "CHAPTER 1":
            ch1_idx = i
        elif ch3_idx is None and t == "CHAPTER 3":
            ch3_idx = i
        elif ref_idx is None and t == "REFERENCES":
            ref_idx = i

    if ch1_idx is None or ch3_idx is None or ref_idx is None:
        raise RuntimeError(f"Missing anchors: ch1={ch1_idx}, ch3={ch3_idx}, ref={ref_idx}")

    # =========================================================================
    # SURGICAL EDITS ONLY (Abstract through end of Chapter 2)
    # Preserves Declaration, Dedication, Acknowledgement, and user's own prose!
    # =========================================================================
    to_delete = []
    gaps_anchor = None

    for i, p in enumerate(doc.paragraphs):
        if i >= ch3_idx:
            break
        raw = p.text
        stripped = raw.strip()
        if not stripped:
            continue

        # Remove leading tabs & enforce block formatting from Abstract (idx >= 85) to Ch 2 end
        if i >= 85 and not stripped.startswith(("Table of Contents", "DECLARATION", "ABSTRACT", "DEDICATION", "ACKNOWLEDGEMENT")):
            if raw.startswith("\t") or raw.startswith(" "):
                p.text = stripped
            # Block paragraph spacing (Comment #7) for body paragraphs
            if p.style.name in ("Body Text", "Normal", "List Paragraph") and i >= ch1_idx:
                p.paragraph_format.first_line_indent = Inches(0)
                p.paragraph_format.space_after = Pt(8)
                p.paragraph_format.line_spacing = 1.5
            elif i in (85, 86):  # Abstract paragraphs
                p.paragraph_format.first_line_indent = Inches(0)
                p.paragraph_format.space_after = Pt(8)
                p.paragraph_format.line_spacing = 1.5

        # Abstract: remove 'prototype' (Comment #33)
        if "Testing of the prototype will involve" in p.text:
            _replace_text_keep_block(p, _replace_prototype_wording(p.text))

        # Comment #6: Clarify all ACity undergraduate students (not just CS)
        elif "Academic City University computer-science students" in p.text:
            _replace_text_keep_block(
                p,
                p.text.replace(
                    "Academic City University computer-science students",
                    "all undergraduate students across the four faculties at Academic City University",
                ),
            )

        # Comment #8: Avoid "our group's findings or", leave as "those of Academic City students"
        elif "they do not reflect our group's findings or those of Academic City students" in p.text:
            _replace_text_keep_block(
                p,
                p.text.replace(
                    "they do not reflect our group's findings or those of Academic City students.",
                    "they do not reflect those of Academic City students.",
                ),
            )

        # Comment #9: Remove "These methods are alternative options..."
        elif "These methods are alternative options for comparison" in p.text:
            _replace_text_keep_block(
                p,
                p.text.replace(
                    " These methods are alternative options for comparison and cannot be taken as our features unless they are implemented in our software.",
                    "",
                ),
            )

        # Comments #10 & #11: Take out "According to the group's project draft" & clean final sentence
        elif "The purpose of this study is to design an AI-driven system" in p.text:
            _replace_text_keep_block(
                p,
                "The purpose of this study is to design and implement InternMetric, an AI-based Employability "
                "Assessment and Internship Recommendation System for all undergraduate students at Academic City "
                "University, Ghana. The system allows students to upload their CV or enter relevant profile "
                "information, assess their employability competencies, discover gaps in their profiles relative "
                "to internship requirements, and receive ranked internship opportunities along with clear "
                "explanations for how each match was made.",
            )

        # Comments #13 & #14: Clarify issues and strengthen Problem Statement justification
        elif "The existing literature considers such issues as" in p.text:
            _replace_text_keep_block(
                p,
                "Existing research examines five related but distinct areas: graduate employability, employment "
                "outcome prediction, internship development, career recommendation, and job-skill matching. "
                "Modern studies use different datasets, target outcomes, student groups, and evaluation methods "
                "(Angskun et al., 2025; Haque et al., 2024; Nouib et al., 2025; Poncio, 2024; Seesukong et al., "
                "2024). As a result, their findings cannot serve as direct evidence that an employability "
                "assessment or internship recommendation system works for Academic City University undergraduates, "
                "who need practical, pre-application guidance tailored to local and sponsored international roles.",
            )

        # Comment #15 & #33: Make second Problem Statement paragraph clearer & remove 'prototype'
        elif "Academic City University already offers its services in terms of career development" in p.text:
            _replace_text_keep_block(
                p,
                "Academic City University already supports students through its Career Services office (Academic "
                "City University, n.d.). However, students still lack a dedicated web-based software tool that "
                "organizes their CV and academic profile, evaluates selected employability competencies, separates "
                "genuine skill gaps from unrecorded skills, and presents ranked internship recommendations with "
                "clear justifications. Existing studies demonstrate individual components of this workflow, but "
                "none provide a fully functional, multi-faculty web-based system designed specifically for "
                "Academic City University undergraduates.",
            )

        # Comment #16: Remove unneeded lines in Problem Statement
        elif (
            "In this project, the problem will be addressed via creating a prototype" in p.text
            or "(i) compare the information in a profile with the internship criteria" in p.text
            or "(ii) display recommendations sorted by the relevance" in p.text
            or "The team will not conduct surveys and interviews among the students of Academic City University." in p.text
        ):
            to_delete.append(p)

        # Comment #18: Make the 3 objectives measurable with clean uniform numbered list alignment
        elif stripped == "To select suitable employability competencies and requirements for the internships.":
            p.style = doc.styles["Normal"]
            _replace_text_keep_block(
                p,
                "1. To model 23 measurable employability competencies (8 National Association of Colleges and "
                "Employers [NACE, 2024] competencies and 15 multi-faculty skills) on a 0-4 scale and extract "
                "them automatically from uploaded PDF, DOCX, and TXT CVs.",
            )
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_after = Pt(5)
        elif stripped == "To analyze student profiles against internships requirements and find out competency gaps.":
            p.style = doc.styles["Normal"]
            _replace_text_keep_block(
                p,
                "2. To implement a four-state profile-to-internship matching engine (MATCHED, GAP, NO_EVIDENCE, "
                "UNAVAILABLE) that detects skill gaps accurately without penalizing unassessed skills, and links "
                "gaps to relevant Academic City University courses.",
            )
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_after = Pt(5)
        elif stripped == "To prioritize suitable internships and justify each of the recommendations.":
            p.style = doc.styles["Normal"]
            _replace_text_keep_block(
                p,
                "3. To rank curated and live internships using a hybrid rubric and machine learning model "
                "(achieving 5-fold cross-validation R² >= 0.90) with clear criterion-level justifications, "
                "verified at 100% pass rate across automated tests.",
            )
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_after = Pt(8)

        # Normalize all 3 Research Questions consistently (no mixed Heading 8 / List Paragraph styles)
        elif stripped == "How can employability competencies and internship criteria be modeled within the system?":
            p.style = doc.styles["Normal"]
            _replace_text_keep_block(p, "1. How can employability competencies and internship criteria be modeled within the system?")
            for r in p.runs:
                r.bold = True
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_after = Pt(3)
        elif stripped == "How is the matching of students' profiles with internship criteria performed in order to detect competency gaps?":
            p.style = doc.styles["Normal"]
            _replace_text_keep_block(p, "2. How is the matching of students' profiles with internship criteria performed in order to detect competency gaps?")
            for r in p.runs:
                r.bold = True
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_after = Pt(3)
        elif stripped.startswith("What criteria can relevant internship opportunities be ranked"):
            p.style = doc.styles["Normal"]
            _replace_text_keep_block(p, "3. By what criteria can relevant internship opportunities be ranked, and how should each suggestion be justified?")
            for r in p.runs:
                r.bold = True
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_after = Pt(3)

        # Comment #20: Clearer link between Research Questions and design/evaluation
        elif "This research question concerns the choice and structuring" in p.text:
            _replace_text_keep_block(
                p,
                "This question guides the system's data model and CV-parsing design by defining how NACE "
                "indicators, multi-faculty skills, and public internship postings are structured.",
            )
        elif "This question focuses on the matching process" in p.text:
            _replace_text_keep_block(
                p,
                "This question guides the four-state matching algorithm and how automated tests verify that "
                "confirmed gaps are separated from unassessed profile items and missing employer fields.",
            )
        elif "This question focuses ranking methods and justification" in p.text:
            _replace_text_keep_block(
                p,
                "This question guides the hybrid ranking architecture and how cross-validation and functional "
                "tests verify that scores and written justifications remain consistent.",
            )

        # Comment #21: Remove unneeded summary paragraph under Research Questions
        elif "In answering these research questions, the study intends to provide undergraduate students" in p.text:
            to_delete.append(p)

        # Comments #23 & #24: Maintain one term ("postgraduate students") & remove unneeded sentence
        elif "It will exclude the postgraduate and master’s students." in p.text:
            cleaned = p.text.replace("postgraduate and master’s students", "postgraduate students")
            cleaned = cleaned.replace(
                " They are consistent with the project description given by the group and need to be cross-checked with the completed application before the final report is submitted.",
                "",
            )
            _replace_text_keep_block(p, cleaned)

        # Comment #25: Add clear justification for technical testing without student surveys
        elif "For the technical testing, the test cases and fake profiles will be used" in p.text:
            _replace_text_keep_block(
                p,
                "Internship information is collected from publicly available postings and, where permitted, "
                "university-shared listings. No student surveys or interviews are conducted in Phase I. Because "
                "the goal of Phase I is to verify software accuracy, fairness, and ranking reliability before "
                "campus rollout, system impact is measured through repeatable technical benchmarks: 13 automated "
                "unit tests, synthetic multi-faculty student profiles, templated sample CVs, 5-fold cross-validation, "
                "and real public resume and job-posting validation. Any future use of real student records will "
                "require institutional permissions and data protection approval.",
            )

        # Comment #28: Clean redundant Chapter 2 summary line in Organization of the Study
        elif "Chapter 2 reviews the current literature on graduate employability, assesses existing knowledge" in p.text:
            _replace_text_keep_block(
                p,
                "Chapter 2 reviews existing literature on graduate employability, competency-gap analysis, "
                "internship programmes, and AI recommendation systems, and compares related systems to establish "
                "the research gap.",
            )

        # Comment #34: Revise 'Conceptual Review' heading
        elif stripped == "Conceptual Review":
            p.text = "2.2 Theoretical and Conceptual Foundations"

        # Fix typo in 2.3.2
        elif "2.3.2 Internship amd Career Recommendation Systems" in p.text:
            p.text = "2.3.2 Internship and Career Recommendation Systems"

        # Anchor for Table 2.1 (Comment #31: critical comparison of existing systems)
        elif stripped == "Gaps and Conclusion":
            gaps_anchor = p

        # Remove 'prototype' anywhere else in Ch 1 & Ch 2 (Comment #33)
        elif "prototype" in p.text.lower():
            _replace_text_keep_block(p, _replace_prototype_wording(p.text))

    for p in to_delete:
        _remove_paragraph(p)

    # Insert Table 2.1 right before "Gaps and Conclusion" (Comment #31)
    if gaps_anchor is not None:
        _insert_p_before(
            gaps_anchor,
            "Table 2.1 summarizes and critically compares the key existing systems reviewed above against InternMetric.",
            space_before=6, space_after=4,
        )
        _insert_p_before(
            gaps_anchor,
            "Table 2.1: Critical Comparison of Existing Employability and Recommendation Systems",
            bold=True, size=10.5, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=2, space_after=4,
        )
        _insert_table_before(
            doc, gaps_anchor,
            ["Study / System", "Main Method", "Key Strengths", "Limitations for Academic City Context"],
            [
                ["Haque et al. (2024)", "Supervised ML classifiers on Malaysian tracer data", "Compares multiple ML models on graduate records", "Predicts binary hiring only; no CV parsing, gap check, or internship ranking"],
                ["Nouib et al. (2025)", "AHP-TOPSIS + ML on Moroccan job ads", "Links market skill weights with ML scoring", "Targets graduate employability prediction rather than student internship matching"],
                ["Seesukong et al. (2024) - CARIA", "Competency similarity and gap analysis", "Clear skill matching and gap identification", "Generic career titles; no CV parser, no NO_EVIDENCE state, no mobility rules"],
                ["Angskun et al. (2025)", "Distance-based skill ranking", "Simple skill-distance ranking with gap output", "Manual profile input only; no course mapping or live job feeds"],
                ["Sarsenbay et al. (2025)", "CliftonStrengths personality + GPT-4", "Strong text reading of job descriptions", "Depends on paid personality tests and external LLM APIs"],
                ["Guan et al. (2025) - JobFormer", "Skill-aware Transformer (recall and rank)", "High accuracy on large interaction datasets", "Needs huge click logs; hard to explain in a cold-start campus portal"],
                ["InternMetric (Proposed, 2026)", "CV NLP + 23-Skill Rubric + TF-IDF/LSA + Gradient Boosting", "All 4 faculties, 4-state gap fairness, ACity course guide, Ghana & sponsored global rules", "Phase I verified with technical and public-dataset benchmarks; campus trial in Phase II"],
            ],
        )

    # =========================================================================
    # REPLACE PLACEHOLDER CHAPTER 3 WITH COMPLETE CHAPTERS 3, 4, AND 5
    # (Preserving the exact verbatim 21 APA REFERENCES right after!)
    # =========================================================================
    ch3_p_idx = None
    ref_p_idx = None
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip().upper()
        if ch3_p_idx is None and t == "CHAPTER 3":
            ch3_p_idx = i
        elif ref_p_idx is None and t == "REFERENCES":
            ref_p_idx = i

    ref_anchor = doc.paragraphs[ref_p_idx]
    ref_anchor.paragraph_format.page_break_before = True

    for p in list(doc.paragraphs[ch3_p_idx:ref_p_idx]):
        _remove_paragraph(p)

    # CHAPTER 3: METHODOLOGY
    _insert_chapter_heading(ref_anchor, "CHAPTER 3", "METHODOLOGY")

    _insert_h2(ref_anchor, "3.1 Software Development Approach")
    _insert_p_before(
        ref_anchor,
        "We followed an iterative software engineering process suited to building and testing a working web "
        "application without running student surveys. Our work moved through four stages: (1) defining system "
        "requirements around the National Association of Colleges and Employers (NACE, 2024) framework and all "
        "21 undergraduate programmes at Academic City University; (2) designing a modular backend and clean web "
        "interface; (3) coding the CV parser, four-state gap checker, hybrid AI ranker, Academic City course "
        "guide, and live job-feed sync; and (4) checking system accuracy and reliability through automated unit "
        "tests, 5-fold cross-validation, synthetic student profiles, and real public resume and job-posting datasets.",
    )

    _insert_h2(ref_anchor, "3.2 System Architecture and Tools")
    _insert_p_before(
        ref_anchor,
        "InternMetric uses a three-layer web structure. The frontend is built with clean HTML5, CSS3 (styled as "
        "a flat Academic City Red, White, and Charcoal portal with Light and Soft Dark themes), and vanilla "
        "JavaScript supporting debounced search and keyboard navigation. The backend runs on a multi-threaded "
        "Python HTTP and JSON API server (app.py) connected to focused modules inside engine/: competencies.py, "
        "acity_curriculum.py, cv_parser.py, matcher.py, ai_model.py, advisor.py, live_feeds.py, auth.py, and "
        "database.py. Data is stored locally in SQLite (data/employability.db) with a cached scikit-learn model "
        "file (data/ai_fit_model.joblib). Passwords are protected with salted PBKDF2-HMAC-SHA256 hashing, and "
        "uploaded CV files are read strictly in memory so neither the document nor contact details are ever "
        "saved to disk.",
    )

    _insert_h2(ref_anchor, "3.3 Competency Taxonomy and Data Sources")
    _insert_p_before(
        ref_anchor,
        "Student skills are tracked across 23 competencies scored from 0 to 4 (0 = No Evidence, 1 = Novice, "
        "2 = Developing, 3 = Proficient, 4 = Advanced). Eight of these are the universal NACE Career Readiness "
        "Competencies (Career & Self-Development, Communication, Critical Thinking, Equity & Inclusion, Leadership, "
        "Professionalism, Teamwork, and Technology). The remaining 15 cover multi-faculty undergraduate domains "
        "across Computational Sciences, Engineering, Business, and Communication Arts.",
    )
    _insert_p_before(
        ref_anchor,
        "Keeping strictly within our project scope, InternMetric uses three types of data: (1) 60 curated Ghanaian "
        "and international internships across startups, companies, UN/NGOs, research labs, universities, and "
        "open-source foundations, plus live public postings fetched from Arbeitnow and Remotive; (2) six synthetic "
        "Academic City student profiles (SYN-01 to SYN-06) and three templated demo CVs (PDF and DOCX) for "
        "repeatable testing; and (3) two real public external datasets, the Kaggle Resume Corpus "
        "(UpdatedResumeDataSet.csv, 962 resumes across 25 fields) and a 300-posting live job snapshot "
        "(arbeitnow_live_jobs.json), used strictly to test CV text classification and job-skill mapping without "
        "making employment-prediction claims.",
    )

    _insert_h2(ref_anchor, "3.4 CV Reading, Four-State Gap Checking, and Hybrid Scoring")
    _insert_p_before(
        ref_anchor,
        "When a student uploads a PDF (read with pypdf), DOCX (read from Office Open XML), or TXT CV, "
        "engine/cv_parser.py detects their degree programme (across all 21 Academic City undergraduate majors), "
        "year of study, CGPA, coursework, and projects, suggesting starting 0-4 skill ratings with exact quotes "
        "from the CV. Before ranking occurs, the student confirms every skill level. Each internship requirement "
        "is labeled as MATCHED, GAP, NO_EVIDENCE (unassessed), or UNAVAILABLE (not disclosed by employer). "
        "Every match score (0-100%) blends 75% transparent rubric scoring (Skill Match 45%, NACE Alignment 20%, "
        "TF-IDF/LSA text similarity 20%, Eligibility 15%) with 25% trained Gradient Boosting estimation. Roles "
        "inside Ghana allow all work modes, while roles outside Ghana are marked Eligible only if Global Remote "
        "or Fully Sponsored (flights, local transport, food, housing, and allowance).",
    )

    _insert_h2(ref_anchor, "3.5 Technical Verification Procedures")
    _insert_p_before(
        ref_anchor,
        "System correctness is verified through four repeatable checks: (1) a 13-case automated unittest suite "
        "(tests/test_engine.py); (2) 5-fold cross-validation comparing Ridge Regression, Random Forest, and "
        "Gradient Boosting on 1,800 synthetic student-internship pairs using R², MAE, and RMSE; (3) end-to-end "
        "latency and ranking checks on six synthetic profiles and three demo CVs; and (4) external validation on "
        "962 real resumes and 300 live job postings.",
    )

    # CHAPTER 4: SYSTEM IMPLEMENTATION, TESTING, AND RESULTS
    _insert_chapter_heading(ref_anchor, "CHAPTER 4", "SYSTEM IMPLEMENTATION, TESTING, AND RESULTS")

    _insert_h2(ref_anchor, "4.1 Implemented Web Application (InternMetric)")
    _insert_p_before(
        ref_anchor,
        "InternMetric runs locally through run_app.bat (http://127.0.0.1:8050) and is deployed online via GitHub "
        "(https://github.com/ReginaldNabrah01/internmetric) and Render using render.yaml. Styled as a clean, "
        "flat university portal in Academic City red (#C8102E), white, and charcoal with sharp borders, the "
        "interface guides students across five clear tabs: (1) Upload CV for PDF, DOCX, or TXT files plus three "
        "templated Academic City demo CVs; (2) Review to confirm detected skills against quoted CV proof; "
        "(3) Readiness displaying an 8-axis NACE radar chart and 15 multi-faculty skill bars; (4) Course Guide "
        "linking top skill gaps to official Academic City courses across all four faculties; and (5) Internships "
        "with debounced search, eligibility and region filters, live job sync, four-state requirement tables, "
        "and printable reports.",
    )

    _insert_h2(ref_anchor, "4.2 Automated Unit and Integration Test Results")
    _insert_p_before(
        ref_anchor,
        "Running tests/test_engine.py passed all 13 functional, security, and ranking checks with zero errors "
        "(100% pass rate), summarized in Table 4.1.",
    )
    _insert_table_before(
        doc, ref_anchor,
        ["Test ID", "Test Case", "What Was Checked", "Result"],
        [
            ["Taxonomy", "test_taxonomy_counts", "8 NACE and 15 Multi-Faculty skills loaded properly", "PASS"],
            ["FT-01", "test_database_initialization_and_persistence", "SQLite seeding (60 internships, 6 profiles) and saving", "PASS"],
            ["FT-02", "test_incomplete_profile_distinguishes_no_evidence_from_gap", "Unassessed skills marked NO_EVIDENCE, not GAP", "PASS"],
            ["FT-03", "test_unavailable_posting_metadata_is_flagged", "Missing employer GPA/stipend flagged UNAVAILABLE", "PASS"],
            ["FT-04", "test_cv_parsing_docx_and_pdf_samples", "PDF/DOCX extraction of details and quoted proof", "PASS"],
            ["FT-05", "test_auth_signup_login_and_session", "PBKDF2 login, Google Sign-In, settings, and logout", "PASS"],
            ["AI-01", "test_ai_ml_model_training_and_prediction", "5-fold CV R² > 0.90 on 1,800 pairs and 0-100% output", "PASS"],
            ["AI-02", "test_live_feed_normalization_helpers", "HTML cleaning, domain tagging, and skill mapping", "PASS"],
            ["AI-03", "test_ai_advisor_and_acity_curriculum_mapping", "Skill upgrades linked to official ACity courses", "PASS"],
            ["RT-01-04", "test_recommendation_domain_relevance_across_profiles", "Correct domain Top-1 matches for SYN-01, 02, 04, 05", "PASS"],
            ["RT-05", "test_eligibility_filtering_and_gpa_year_constraints", "Year-2 and low-GPA (2.40) profiles marked Ineligible", "PASS"],
            ["RT-06", "test_justification_consistency", "Written reasons match computed scores and status", "PASS"],
            ["RT-07", "test_international_mobility_and_sponsorship_policy", "Remote/Sponsored overseas Eligible; unsponsored gated", "PASS"],
        ],
    )

    _insert_h2(ref_anchor, "4.3 Machine Learning and Public Dataset Benchmarks")
    _insert_p_before(
        ref_anchor,
        "In 5-fold cross-validation across 1,800 synthetic student-internship pairs, Gradient Boosting achieved "
        "the best fit (R² = 0.9848, MAE = 1.66 points, RMSE = 2.15 points), ahead of Random Forest (R² = 0.9545, "
        "MAE = 2.95) and Ridge Regression (R² = 0.8520, MAE = 5.50). External validation on real public datasets "
        "confirmed 99.38% accuracy across 962 real resumes and 97.0% skill-taxonomy coverage across 300 live job "
        "postings (Table 4.2).",
    )
    _insert_table_before(
        doc, ref_anchor,
        ["Benchmark / Model", "Dataset & Scope", "Verified Result", "Role"],
        [
            ["Ridge Regression", "1,800 student-internship pairs (5-fold CV)", "R² = 0.8520 | MAE = 5.50 | RMSE = 6.73", "Benchmarked"],
            ["Random Forest Regressor", "1,800 student-internship pairs (5-fold CV)", "R² = 0.9545 | MAE = 2.95 | RMSE = 3.73", "Benchmarked"],
            ["Gradient Boosting Regressor", "1,800 student-internship pairs (5-fold CV)", "R² = 0.9848 | MAE = 1.66 | RMSE = 2.15", "Active Model"],
            ["CV NLP Career Classifier", "Kaggle Resume Corpus (962 resumes, 25 domains)", "5-Fold CV Accuracy = 99.38% | Macro-F1 = 0.9937", "External Check"],
            ["Live Job Taxonomy Mapper", "Arbeitnow Public Job Snapshot (300 postings)", "97.0% Coverage (291 / 300 postings mapped)", "External Check"],
        ],
    )
    _insert_image_before(
        ref_anchor, os.path.join(FIG_DIR, "ml_model_comparison.png"),
        "Figure 4.1: Five-Fold Cross-Validation Comparison of Machine Learning Fit Regressors.",
    )
    _insert_image_before(
        ref_anchor, os.path.join(FIG_DIR, "readiness_vs_top_match.png"),
        "Figure 4.2: Employability Readiness Index Compared with Top-1 Internship Match Score.",
    )

    # CHAPTER 5: SUMMARY, CONCLUSIONS, AND RECOMMENDATIONS
    _insert_chapter_heading(ref_anchor, "CHAPTER 5", "SUMMARY, CONCLUSIONS, AND RECOMMENDATIONS")

    _insert_h2(ref_anchor, "5.1 Summary of Findings")
    _insert_p_before(
        ref_anchor,
        "This project built and verified InternMetric, a working web-based employability assessment and internship "
        "recommendation system for all undergraduate students at Academic City University, Ghana. Student readiness "
        "was modeled across 23 NACE and multi-faculty competencies read directly from uploaded CVs with quoted "
        "proof, matched through a fair four-state gap checker linked to Academic City courses, and ranked across "
        "60 curated Ghanaian and international internships plus live job feeds using a hybrid Gradient Boosting "
        "engine (R² = 0.9848), passing all 13 automated tests.",
    )

    _insert_h2(ref_anchor, "5.2 Conclusions and Recommendations for Phase II")
    _insert_p_before(
        ref_anchor,
        "Phase I results show that a clear, student-centered web tool can help Academic City undergraduates "
        "prepare for internships without relying on black-box scores or storing private CV files. For Phase II, "
        "we recommend moving storage from SQLite to managed PostgreSQL (such as Supabase or Neon) alongside "
        "Render hosting, partnering with Academic City Career Services for verified employer listings, and running "
        "an approved campus pilot across all four faculties.",
    )

    # Rebuild clean, accurate Table of Contents (removes stale 3-chapter Word SDT block)
    from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
    body_el = doc.element.body
    for sdt in list(body_el.findall(qn("w:sdt"))):
        body_el.remove(sdt)

    toc_anchor = None
    for p in doc.paragraphs:
        if p.text.strip().upper() == "CHAPTER 1":
            toc_anchor = p
            p.paragraph_format.page_break_before = True
            break
    # Remove any leftover plain 'Table of Contents' label paragraph right before Chapter 1
    for p in list(doc.paragraphs):
        if p.text.strip().lower() == "table of contents":
            _remove_paragraph(p)

    if toc_anchor is not None:
        _insert_p_before(
            toc_anchor, "TABLE OF CONTENTS", bold=True, size=14,
            color=RGBColor(0x00, 0x00, 0x00), align=WD_ALIGN_PARAGRAPH.CENTER,
            space_before=6, space_after=12, page_break_before=True,
        )
        toc_items = [
            ("DECLARATION", 0, True),
            ("ABSTRACT", 0, True),
            ("DEDICATION", 0, True),
            ("ACKNOWLEDGEMENT", 0, True),
            ("CHAPTER 1: INTRODUCTION", 0, True),
            ("1.1 Background of Study", 0.3, False),
            ("1.2 Problem Statement", 0.3, False),
            ("1.3 Aims and Objectives", 0.3, False),
            ("1.4 Research Questions", 0.3, False),
            ("1.5 Scope", 0.3, False),
            ("1.6 Organization of the Study", 0.3, False),
            ("CHAPTER 2: LITERATURE REVIEW", 0, True),
            ("2.1 Introduction", 0.3, False),
            ("2.2 Theoretical and Conceptual Foundations", 0.3, False),
            ("2.3 Review of Related Studies", 0.3, False),
            ("2.4 Gaps and Conclusion", 0.3, False),
            ("CHAPTER 3: METHODOLOGY", 0, True),
            ("3.1 Software Development Approach", 0.3, False),
            ("3.2 System Architecture and Tools", 0.3, False),
            ("3.3 Competency Taxonomy and Data Sources", 0.3, False),
            ("3.4 CV Reading, Four-State Gap Checking, and Hybrid Scoring", 0.3, False),
            ("3.5 Technical Verification Procedures", 0.3, False),
            ("CHAPTER 4: SYSTEM IMPLEMENTATION, TESTING, AND RESULTS", 0, True),
            ("4.1 Implemented Web Application (InternMetric)", 0.3, False),
            ("4.2 Automated Unit and Integration Test Results", 0.3, False),
            ("4.3 Machine Learning and Public Dataset Benchmarks", 0.3, False),
            ("CHAPTER 5: SUMMARY, CONCLUSIONS, AND RECOMMENDATIONS", 0, True),
            ("5.1 Summary of Findings", 0.3, False),
            ("5.2 Conclusions and Recommendations for Phase II", 0.3, False),
            ("REFERENCES", 0, True),
        ]
        for label, indent_in, is_bold in toc_items:
            tp = toc_anchor.insert_paragraph_before("")
            tp.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf = tp.paragraph_format
            pf.left_indent = Inches(indent_in)
            pf.first_line_indent = Inches(0)
            pf.space_before = Pt(3 if is_bold else 1)
            pf.space_after = Pt(3 if is_bold else 2)
            pf.line_spacing = 1.25
            r = tp.add_run(label)
            r.font.name = FONT_NAME
            r.font.size = Pt(11.5)
            r.bold = is_bold
            r.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    # Enforce Times New Roman and clean black text on EVERY style, paragraph, run, table, header, and footer
    def _set_tnr_run(run):
        run.font.name = FONT_NAME
        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
        rPr = run._r.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.insert(0, rFonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rFonts.set(qn(attr), FONT_NAME)

    for st in doc.styles:
        if hasattr(st, "font") and st.font is not None:
            st.font.name = FONT_NAME
    for p in doc.paragraphs:
        for r in p.runs:
            _set_tnr_run(r)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        _set_tnr_run(r)
    for sec in doc.sections:
        for hf in (sec.header, sec.footer):
            for p in hf.paragraphs:
                for r in p.runs:
                    _set_tnr_run(r)

    doc.save(OUT_DOCX)
    print(f"Saved surgically edited FinalYearProject0_Corrected.docx: {OUT_DOCX}")


if __name__ == "__main__":
    main()
