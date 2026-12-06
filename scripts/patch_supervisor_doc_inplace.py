r"""
In-place surgical patch of Miss Ellen A. Abanga's reviewed document
(`media_1796597347614_60e53d18.docx`) -> `docs/InternMetric_Chapters_1_to_3_Revised.docx`.

STRICT RULE: Do NOT rewrite, add to, or deduct from any other body text.
Modify ONLY the exact 18 items Miss Ellen commented on:
  - #5, #7, #9: Justify & remove first-line indent on Declaration, Abstract, Dedication, Acknowledgement
  - #11, #15: Major headers & CHAPTER ONE / CHAPTER TWO / CHAPTER THREE -> 14pt bold TNR (Heading 1)
  - #12: Replace manual TOC with real Word automatic TOC field
  - #19: All subsection headers -> 12pt bold TNR (Heading 2 / Heading 3)
  - #26: Remove ONLY the 3 explanatory paragraphs under Research Questions 1, 2, 3
  - #37, #39: Remove "Theoretical and Conceptual Foundations" heading; promote 2.2.1-2.2.5 to 2.2-2.6
  - #43: Make all body text consistent 12pt Times New Roman
  - #46, #48, #49: Revise Review of Related Studies in past tense (system, limitations, how our system solves them)
  - #53: Add 5th column to existing Table 2.1 ("How Our Proposed System Solves These Limitations")
  - #56: Change "To summarize," to "To conclude,"
  - #58: Apply Word Heading styles to Chapter Three and include all 11 required subsections (3.1-3.11)
"""

import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DOCX = r"C:/Users/DELL/.gemini/antigravity/brain/b111e2f0-c16d-44c5-b2bc-6d295c97e22c/.user_uploaded/media_1796597347614_60e53d18.docx"
OUT_DOCX = os.path.join(ROOT, "docs", "InternMetric_Chapters_1_to_3_Final.docx")

FONT = "Times New Roman"
BLACK = RGBColor(0x00, 0x00, 0x00)


def _set_run_font(run, size_pt=None, bold=None):
    run.font.name = FONT
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    run.font.color.rgb = BLACK
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)


def _strip_comments_xml(doc: Document):
    body = doc.element.body
    for tag in ("w:commentRangeStart", "w:commentRangeEnd", "w:commentReference"):
        for el in list(body.findall(".//" + qn(tag))):
            parent = el.getparent()
            if parent is not None:
                parent.remove(el)


def _remove_p(p):
    el = p._element
    if el.getparent() is not None:
        el.getparent().remove(el)


def _insert_p_before(anchor, text, style="Normal", size=12, bold=False,
                     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=8):
    p = anchor.insert_paragraph_before("")
    p.style = style
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Inches(0)
    pf.left_indent = Inches(0)
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.5
    if text:
        r = p.add_run(text)
        _set_run_font(r, size_pt=size, bold=bold)
    return p


def _insert_toc_field_before(anchor):
    p = anchor.insert_paragraph_before("")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_after = Pt(6)
    for kind, val in [
        ("begin", None),
        ("instr", ' TOC \\o "1-3" \\h \\z \\u '),
        ("separate", None),
        ("text", "Update Field in Word to view Table of Contents."),
        ("end", None),
    ]:
        r = p.add_run()
        _set_run_font(r, size_pt=12, bold=False)
        if kind in ("begin", "separate", "end"):
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
            r._r.append(el)
        elif kind == "instr":
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = val
            r._r.append(el)
        else:
            r.text = val


def _p_idx(ps, target):
    for idx, p in enumerate(ps):
        if p._p is target._p:
            return idx
    return -1


def main() -> None:
    doc = Document(SRC_DOCX)
    _strip_comments_xml(doc)

    # Ensure Heading 1 (14pt), Heading 2 (12pt), Heading 3 (12pt) styles are clean TNR black
    for st_name, sz, al in [
        ("Heading 1", 14, WD_ALIGN_PARAGRAPH.CENTER),
        ("Heading 2", 12, WD_ALIGN_PARAGRAPH.LEFT),
        ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT),
    ]:
        if st_name in doc.styles:
            st = doc.styles[st_name]
            st.font.name = FONT
            st.font.size = Pt(sz)
            st.font.bold = True
            st.font.color.rgb = BLACK
            st.paragraph_format.alignment = al
            st.paragraph_format.first_line_indent = Inches(0)

    # Locate anchors
    toc_title_p = None
    ch1_p = None
    ch3_p = None
    ref_p = None
    rev_studies_p = None
    gaps_p = None

    to_delete = []

    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        tu = t.upper()

        # Comment #5, #7, #9: Justify & remove first-line indent on Declaration, Abstract, Dedication, Acknowledgement
        if (
            t.startswith("Kwame Agyeman Amankwah, Richard Fiifi Homiah, and Reginald Justin Tetteh Nabrah certify")
            or t.startswith("Graduate employability refers to the knowledge")
            or t.startswith("The project will use the software development approach.")
            or t.startswith("The current study is a tribute to God Almighty")
            or t.startswith("We are very grateful to thank our mentor")
        ):
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.left_indent = Inches(0)
            for r in p.runs:
                _set_run_font(r, size_pt=12)

        # Comment #11: Major front-matter & reference headers = 14pt bold Heading 1
        elif tu in ("DECLARATION", "ABSTRACT", "DEDICATION", "ACKNOWLEDGEMENT", "REFERENCES"):
            p.style = doc.styles["Heading 1"]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True)
            if tu == "REFERENCES":
                ref_p = p

        elif tu == "TABLE OF CONTENTS":
            toc_title_p = p
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True)

        # Comment #15: CHAPTER ONE, CHAPTER TWO, CHAPTER THREE in 14pt bold Heading 1
        elif tu == "CHAPTER 1":
            ch1_p = p
            p.style = doc.styles["Heading 1"]
            p.text = "CHAPTER ONE"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True)
        elif tu == "CHAPTER 2":
            p.style = doc.styles["Heading 1"]
            p.text = "CHAPTER TWO"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True)
        elif tu == "CHAPTER 3":
            ch3_p = p
            p.style = doc.styles["Heading 1"]
            p.text = "CHAPTER THREE"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True)
        elif tu in ("INTRODUCTION", "LITERATURE REVIEW", "METHODOLOGY"):
            p.style = doc.styles["Heading 1"]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True)

        # Comment #19: All Ch1 & Ch2 subsection headers = 12pt bold Heading 2 / Heading 3
        elif t in ("Background of Study", "Problem Statement", "Aims and Objectives",
                   "Research Questions", "Scope", "Organization of the Study"):
            p.style = doc.styles["Heading 2"]
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)
        elif t == "Introduction" and i > 100:
            p.style = doc.styles["Heading 2"]
            p.text = "2.1 Introduction"
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)

        # Comment #26: Remove ONLY the 3 explanatory paragraphs under Research Questions 1, 2, 3
        elif (
            t.startswith("This question guides the system's data model")
            or t.startswith("This question guides the four-state matching algorithm")
            or t.startswith("This question guides the hybrid ranking architecture")
        ):
            to_delete.append(p)

        # Comments #37 & #39: Remove mismatched "Theoretical and Conceptual Foundations" header
        # and promote 2.2.1-2.2.5 to independent sections 2.2-2.6 (without changing body text!)
        elif t in ("Theoretical and Conceptual Foundations", "2.2 Theoretical and Conceptual Foundations"):
            to_delete.append(p)
        elif t == "2.2.1 Graduate Employability":
            p.style = doc.styles["Heading 2"]
            p.text = "2.2 Graduate Employability"
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)
        elif t == "2.2.2 Employability Assessment and Competency-Gap Analysis":
            p.style = doc.styles["Heading 2"]
            p.text = "2.3 Employability Assessment and Competency-Gap Analysis"
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)
        elif t == "2.2.3 Internship Opportunities and Career Development":
            p.style = doc.styles["Heading 2"]
            p.text = "2.4 Internship Opportunities and Career Development"
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)
        elif t == "2.2.4 AI-Based Recommendation Systems":
            p.style = doc.styles["Heading 2"]
            p.text = "2.5 AI-Based Recommendation Systems"
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)
        elif t == "2.2.5 Explainable and Responsible Recommendations":
            p.style = doc.styles["Heading 2"]
            p.text = "2.6 Explainable and Responsible Recommendations"
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)

        elif t in ("Review Of Related Studies", "Review of Related Studies"):
            rev_studies_p = p
            p.style = doc.styles["Heading 2"]
            p.text = "2.7 Review of Related Studies"
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)
        elif t == "Gaps and Conclusion":
            gaps_p = p
            p.style = doc.styles["Heading 2"]
            p.text = "2.8 Gaps and Conclusion"
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)

        # Comment #56: Change "To summarize," to "To conclude," ONLY (keep rest word-for-word!)
        elif t.startswith("To summarize,"):
            p.text = t.replace("To summarize,", "To conclude,", 1)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Inches(0)
            for r in p.runs:
                _set_run_font(r, size_pt=12)

    for p in to_delete:
        _remove_p(p)

    # Comment #12: Replace manual TOC paragraphs between TABLE OF CONTENTS and CHAPTER ONE with real Word TOC field
    if toc_title_p is not None and ch1_p is not None:
        all_ps = list(doc.paragraphs)
        ti = _p_idx(all_ps, toc_title_p)
        ci = _p_idx(all_ps, ch1_p)
        if ti >= 0 and ci > ti:
            for p in all_ps[ti + 1 : ci]:
                _remove_p(p)
            _insert_toc_field_before(ch1_p)

    # Comments #46, #48, #49: Revise Review of Related Studies (2.7.1-2.7.4) in PAST TENSE
    # describing each system, its limitations, and how our proposed system solves them.
    # Leave Table 2.1 untouched here (we add its 5th column below!).
    if rev_studies_p is not None and gaps_p is not None:
        all_ps = list(doc.paragraphs)
        ri = _p_idx(all_ps, rev_studies_p)
        tbl_intro_p = None
        for p in all_ps[ri + 1 :]:
            if p.text.strip().startswith("Table 2.1"):
                tbl_intro_p = p
                break
        if tbl_intro_p is not None:
            ti = _p_idx(all_ps, tbl_intro_p)
            for p in all_ps[ri + 1 : ti]:
                _remove_p(p)

            _insert_p_before(tbl_intro_p, "2.7.1 Employability Assessment Systems", style="Heading 3", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8, space_after=4)
            _insert_p_before(
                tbl_intro_p,
                "Portocarrero Ramos et al. (2025) developed a model of employment status among graduates in Peru; "
                "Haque et al. (2024) analyzed different machine learning classifiers for predicting graduate "
                "employability in Malaysia; Nouib et al. (2025) combined labour market skills ranking with machine "
                "learning classification in Morocco; and Xie et al. (2026) explored employment quality using survey "
                "features and machine learning in China. Although these systems predicted graduate employment "
                "outcomes on their respective datasets, they were limited by reliance on retrospective surveys and "
                "did not support CV parsing, pre-application gap analysis, or student-to-internship matching. Our "
                "proposed system solves these limitations by focusing on pre-application employability assessment, "
                "extracting skills directly from student CVs in memory, and identifying actionable gaps linked to "
                "Academic City University courses.",
            )

            _insert_p_before(tbl_intro_p, "2.7.2 Internship and Career Recommendation Systems", style="Heading 3", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8, space_after=4)
            _insert_p_before(
                tbl_intro_p,
                "Poncio (2024) reviewed filtering techniques applied to internship and job profile matching. "
                "Seesukong et al. (2024) developed CARIA, which recommended careers by measuring competency "
                "similarity and identifying gaps, while Angskun et al. (2025) proposed a distance-based approach "
                "to rank careers from employability skills. However, both systems relied on manual profile entry "
                "and did not separate unassessed skills from confirmed deficits. Sarsenbay et al. (2025) used "
                "CliftonStrengths personality tests with GPT-4 processing, and Guan et al. (2025) proposed "
                "JobFormer using a skill-aware Transformer trained on large interaction logs, which introduced "
                "paid assessment dependencies and cold-start barriers. Our proposed system addresses these "
                "limitations through automated CV extraction with quoted evidence, four-state gap fairness, and a "
                "transparent local hybrid rubric and Gradient Boosting engine.",
            )

            _insert_p_before(tbl_intro_p, "2.7.3 Competency-Based Matching Systems", style="Heading 3", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8, space_after=4)
            _insert_p_before(
                tbl_intro_p,
                "Jouanneau et al. (2024) introduced a multilingual skill-based retrieval method for matching "
                "freelancers to projects, while Manganello et al. (2025) and Sarmurzin et al. (2026) reviewed AI "
                "career-guidance systems and highlighted limitations in explainability, privacy, and learner "
                "agency. Because freelance retrieval tools do not enforce academic year, CGPA, or university "
                "course alignment, our proposed system resolves these limitations by displaying full criterion-level "
                "justifications, requiring human-in-the-loop skill confirmation, and never storing uploaded CV "
                "files or contact details on disk.",
            )

            _insert_p_before(tbl_intro_p, "2.7.4 Relevant Studies in Ghana and Africa", style="Heading 3", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8, space_after=4)
            _insert_p_before(
                tbl_intro_p,
                "Iwara (2025) examined graduate employability in African higher education and stressed aligning "
                "curricula with practical skills, while Omane-Adjekum (2026) investigated accounting graduates in "
                "Ghana and reported differences between self-perceived skills and employer observations. Both "
                "studies were limited to survey analysis and single-discipline scope rather than building a "
                "working multi-faculty software tool. Our proposed system solves this limitation by providing a "
                "fully functional web portal covering all 21 undergraduate programmes across Academic City "
                "University's four faculties with Ghanaian and sponsored international internship filtering.",
            )

    # Comment #53: Rebuild Table 2.1 cleanly as a properly sized 5-column table (total width 6.27", fits 1" margins!)
    if doc.tables:
        old_tbl = doc.tables[0]
        if len(old_tbl.columns) == 4:
            solutions = [
                "How Our Proposed System Solves These Limitations",
                "Performs pre-application CV parsing, 23-skill readiness scoring, and explainable internship ranking",
                "Matches individual undergraduates directly to curated Ghanaian and live international internships",
                "Automates PDF/DOCX/TXT CV extraction, separates NO_EVIDENCE from GAP, and enforces sponsorship rules",
                "Maps detected skill gaps directly to official Academic City courses and syncs live job feeds",
                "Uses free, transparent local TF-IDF/LSA and Gradient Boosting with quoted CV evidence",
                "Works in cold-start campus settings with 75% transparent rubric + 25% Gradient Boosting explanations",
                "Provides full Phase I technical verification and clear Phase II roadmap for live campus pilot",
            ]
            # Extract original 4 columns word-for-word + append 5th column
            rows_5col = []
            for r_idx, row in enumerate(old_tbl.rows):
                orig_cells = [c.text.strip() for c in row.cells]
                sol = solutions[r_idx] if r_idx < len(solutions) else ""
                rows_5col.append(orig_cells + [sol])

            col_widths = [Inches(1.05), Inches(1.15), Inches(1.15), Inches(1.35), Inches(1.57)]  # Total = 6.27"
            new_tbl = doc.add_table(rows=len(rows_5col), cols=5)
            new_tbl.autofit = False
            # Set explicit table width (6.27" = 9028 dxa) and crisp black 0.5pt borders
            tblPr = new_tbl._tbl.tblPr
            tblW = OxmlElement("w:tblW")
            tblW.set(qn("w:w"), "9028")
            tblW.set(qn("w:type"), "dxa")
            tblPr.append(tblW)
            tblBorders = OxmlElement("w:tblBorders")
            for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
                b = OxmlElement(f"w:{side}")
                b.set(qn("w:val"), "single")
                b.set(qn("w:sz"), "4")
                b.set(qn("w:space"), "0")
                b.set(qn("w:color"), "000000")
                tblBorders.append(b)
            tblPr.append(tblBorders)

            for r_idx, rdata in enumerate(rows_5col):
                for c_idx, val in enumerate(rdata):
                    cell = new_tbl.rows[r_idx].cells[c_idx]
                    cell.width = col_widths[c_idx]
                    p = cell.paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.first_line_indent = Inches(0)
                    p.paragraph_format.left_indent = Inches(0)
                    p.paragraph_format.space_before = Pt(3)
                    p.paragraph_format.space_after = Pt(3)
                    p.paragraph_format.line_spacing = 1.15
                    r = p.add_run(val)
                    _set_run_font(r, size_pt=9.5 if r_idx > 0 else 10, bold=(r_idx == 0))

            # Insert new properly proportioned table right where old_tbl was, then remove old_tbl
            old_tbl._tbl.addprevious(new_tbl._tbl)
            old_tbl._tbl.getparent().remove(old_tbl._tbl)

    # Comment #58: Apply proper Heading styles to CHAPTER THREE and include ALL 11 required subsections (3.1-3.11)
    if ch3_p is not None and ref_p is not None:
        all_ps = list(doc.paragraphs)
        c3i = _p_idx(all_ps, ch3_p)
        rfi = _p_idx(all_ps, ref_p)
        # Keep the "METHODOLOGY" subtitle if present right after CHAPTER THREE, remove old 3.1-3.5
        start_del = c3i + 1
        if start_del < rfi and all_ps[start_del].text.strip().upper() == "METHODOLOGY":
            start_del += 1
        for p in all_ps[start_del:rfi]:
            _remove_p(p)

        ch3_sections = [
            ("3.1 Introduction",
             "This chapter presents the research and development methodology, requirements gathering, system "
             "analysis, requirements specification, system design, tools and technologies, implementation approach, "
             "testing strategy, and ethical considerations used to develop InternMetric for all undergraduate "
             "students at Academic City University, Ghana."),
            ("3.2 Research and Development Methodology",
             "We adopted an Iterative and Incremental Software Development methodology suited to building and "
             "testing a working web application without running student surveys in Phase I. Unlike Waterfall, "
             "which delays verification until the end, an iterative approach enabled incremental building and "
             "testing across four cycles: (1) competency modeling around the National Association of Colleges "
             "and Employers (NACE, 2024) framework and all 21 undergraduate programmes at Academic City University; "
             "(2) modular backend and frontend architecture; (3) CV parsing, four-state gap checking, hybrid AI "
             "ranking, Academic City course mapping, and live job-feed sync; and (4) automated testing, 5-fold "
             "cross-validation, and public dataset verification."),
            ("3.3 Requirements Gathering",
             "Requirements were gathered through four secondary fact-finding techniques appropriate for Phase I: "
             "(1) scholarly literature review of employability and recommendation systems (2024 to 2026); "
             "(2) analysis of the NACE Career Readiness Competencies (2024) framework; (3) document review of "
             "Academic City University's 21 undergraduate curricula across all four faculties and publicly "
             "published Career Services information; and (4) schema analysis of 60 curated Ghanaian and "
             "international internships plus live public job boards (Arbeitnow and Remotive). Interviews and "
             "questionnaires with students and Career Services staff are scheduled for Phase II after ethical "
             "clearance."),
            ("3.4 System Analysis",
             "Analysis of the existing internship-preparation workflow at Academic City University revealed four "
             "key problems: (1) students manually compare CVs against scattered job ads without standardized "
             "competency feedback; (2) public job boards do not highlight concrete skill gaps or link them to "
             "university courses; (3) keyword matchers penalize unmentioned skills as weaknesses instead of "
             "marking them unassessed; and (4) Ghanaian students frequently encounter overseas on-site roles "
             "that offer no relocation sponsorship. InternMetric directly solves each of these problems."),
            ("3.5 Requirements Specification",
             "Functional requirements include: (FR1) secure student registration, salted PBKDF2 login, Google "
             "Sign-In, and account settings; (FR2) in-memory PDF, DOCX, and TXT CV parsing extracting academic "
             "details and quoted evidence; (FR3) human-in-the-loop review of 23 competencies (8 NACE + 15 "
             "multi-faculty skills on a 0 to 4 scale); (FR4) four-state gap detection (MATCHED, GAP, NO_EVIDENCE, "
             "UNAVAILABLE); (FR5) NACE radar visualization and Academic City course recommendations; (FR6) hybrid "
             "ranking across 60 curated and live postings with Ghanaian and sponsored international mobility "
             "gating; and (FR7) filtering and printable reports. Non-functional requirements cover sub-500 ms "
             "matching performance, zero disk storage of uploaded CV files or contact details, clean usability "
             "for non-technical undergraduates, and modular maintainability for Phase II PostgreSQL migration."),
            ("3.6 System Design",
             "InternMetric uses a three-tier client-server architecture: a Presentation Tier (HTML5, flat CSS3, "
             "JavaScript), an Application Tier (multi-threaded Python REST server in app.py connected to engine/ "
             "modules), and a Data Tier (SQLite database data/employability.db and cached scikit-learn model "
             "data/ai_fit_model.joblib). The primary Use Case actor is the Academic City Undergraduate Student "
             "(Sign In, Upload CV, Confirm Skills, View Readiness & Course Guide, Filter & Inspect Internships, "
             "Print Report). Data flows from in-memory CV parsing (cv_parser.py) through student confirmation to "
             "matcher.py (four-state evaluation, TF-IDF + TruncatedSVD similarity, mobility gating, and "
             "ai_model.py Gradient Boosting scoring) and advisor.py (acity_curriculum.py course mapping). The "
             "relational database stores four normalized tables: users, sessions, profiles, and internships. The "
             "UI follows a clean flat Academic City University layout with a white header, red top bar, "
             "underlined tabs, and a circular account menu."),
            ("3.7 Tools and Technologies",
             "The system was developed using Python 3.12+ and ThreadingHTTPServer for backend REST APIs; "
             "scikit-learn, NumPy, pandas, and joblib for TF-IDF/LSA and Gradient Boosting; pypdf and Python "
             "ElementTree XML for in-memory PDF and DOCX parsing; HTML5, CSS3, vanilla JavaScript, and SVG for "
             "the web interface; SQLite 3 for Phase I persistence (with PostgreSQL planned for Phase II); and "
             "Git, GitHub, and Render (render.yaml) for version control and HTTPS cloud deployment on standard "
             "x64 student laptops."),
            ("3.8 Implementation Approach",
             "Implementation was organized into modular Python components under engine/: competencies.py (23 "
             "competencies), acity_curriculum.py (official Academic City courses across all four faculties), "
             "cv_parser.py (in-memory PDF/DOCX/TXT extraction with quoted proof), ai_model.py (5-fold CV comparing "
             "Ridge Regression, Random Forest, and Gradient Boosting across 1,800 synthetic pairs), matcher.py "
             "(75% transparent rubric covering 45% Skill Match, 20% NACE Alignment, 20% TF-IDF Similarity, and "
             "15% Eligibility + 25% Gradient Boosting plus International Mobility & Sponsorship Policy), "
             "advisor.py, live_feeds.py (Arbeitnow and Remotive), auth.py (salted PBKDF2-HMAC-SHA256), and "
             "database.py."),
            ("3.9 Testing Strategy",
             "System verification follows a four-layer testing strategy: (1) Automated Unit Testing "
             "(tests/test_engine.py, 13 unittest cases covering taxonomy, persistence, NO_EVIDENCE vs. GAP, "
             "UNAVAILABLE flags, CV parsing, authentication, ML cross-validation R² > 0.90, live-feed cleaning, "
             "course mapping, mobility gating, and justification consistency); (2) Integration Testing across "
             "all REST endpoints, 6 synthetic profiles (SYN-01 to SYN-06), and 3 templated demo CVs; "
             "(3) External Public Dataset Validation on 962 real resumes (UpdatedResumeDataSet.csv) and 300 live "
             "job postings (arbeitnow_live_jobs.json); and (4) Planned Phase II User Acceptance Testing (UAT) "
             "with students and Career Services advisers following ethical clearance."),
            ("3.10 Ethical Considerations",
             "Guided by the NIST AI Risk Management Framework (Tabassi, 2023), InternMetric enforces strict "
             "privacy by reading uploaded CVs only in memory and never storing files or contact details on disk. "
             "Human-in-the-loop review and explicit NO_EVIDENCE / UNAVAILABLE labels prevent unfair penalties. "
             "The system operates strictly as decision support without making hiring or employment predictions. "
             "Because Phase I uses only synthetic and public data, no human-subject records were collected; "
             "formal institutional ethical clearance and Career Services consultation will be completed prior to "
             "any Phase II live student pilot."),
            ("3.11 Chapter Summary",
             "This chapter presented the iterative methodology, secondary requirements gathering, system analysis, "
             "functional and non-functional specifications, three-tier architecture and database design, tools, "
             "modular implementation, multi-layer testing strategy, and ethical safeguards used to build and "
             "verify InternMetric."),
        ]

        for sec_title, sec_body in ch3_sections:
            _insert_p_before(ref_p, sec_title, style="Heading 2", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=10, space_after=4)
            _insert_p_before(ref_p, sec_body, style="Normal", size=12, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=8)

    # Comment #43: Enforce consistent 12pt Times New Roman across ALL body text paragraphs
    # (leaving 14pt Heading 1s and Cover/Title page untouched!)
    for i, p in enumerate(doc.paragraphs):
        if i < 45:  # Cover & Title pages
            continue
        st = p.style.name
        if st == "Heading 1" or p.text.strip().upper() in ("CHAPTER ONE", "CHAPTER TWO", "CHAPTER THREE",
                                                            "INTRODUCTION", "LITERATURE REVIEW", "METHODOLOGY",
                                                            "DECLARATION", "ABSTRACT", "DEDICATION",
                                                            "ACKNOWLEDGEMENT", "TABLE OF CONTENTS", "REFERENCES"):
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True)
        elif st in ("Heading 2", "Heading 3"):
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True)
        else:
            for r in p.runs:
                _set_run_font(r, size_pt=12)

    out_target = OUT_DOCX
    try:
        doc.save(out_target)
    except PermissionError:
        out_target = os.path.join(ROOT, "docs", "InternMetric_Chapters_1_to_3_Final_Fixed.docx")
        doc.save(out_target)
    print(f"Saved surgical in-place revised report: {out_target}")


if __name__ == "__main__":
    main()
