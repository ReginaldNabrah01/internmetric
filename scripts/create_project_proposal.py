"""
Generate a clean, academic, professional, and simple Project Proposal Word document
(`docs/InternMetric_Project_Proposal.docx`) for supervisor submission at Academic
City University (Faculty of Computational Sciences and Informatics).

- 100% Times New Roman across every element
- Clean black-and-white academic tables (zero coloured shading)
- Justified block paragraphs (zero first-line indent), 1.5 line spacing
- Strict APA 7th Edition citations and references
"""

import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DOCX = os.path.join(ROOT, "docs", "InternMetric_Project_Proposal.docx")
LOGO_PATH = os.path.join(ROOT, "static", "acity-logo.png")

FONT = "Times New Roman"
BLACK = RGBColor(0x00, 0x00, 0x00)


def _set_tnr(run, size=12, bold=False, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = BLACK
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)


def _p(doc, text="", size=12, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
       space_before=0, space_after=8, line_spacing=1.5, left_indent=0.0, first_indent=0.0,
       page_break_before=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    pf.left_indent = Inches(left_indent)
    pf.first_line_indent = Inches(first_indent)
    pf.page_break_before = page_break_before
    if text:
        r = p.add_run(text)
        _set_tnr(r, size=size, bold=bold, italic=italic)
    return p


def _h1(doc, text):
    return _p(doc, text, size=13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              space_before=12, space_after=5, line_spacing=1.3)


def _num_item(doc, num: str, lead: str, body: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Inches(0.35)
    pf.first_line_indent = Inches(-0.25)
    pf.space_before = Pt(0)
    pf.space_after = Pt(5)
    pf.line_spacing = 1.5
    r1 = p.add_run(f"{num} {lead} ")
    _set_tnr(r1, size=12, bold=True)
    r2 = p.add_run(body)
    _set_tnr(r2, size=12, bold=False)
    return p


def _add_bw_table(doc, headers: list[str], rows: list[list[str]]):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    for c, h in enumerate(headers):
        cell = tbl.rows[0].cells[c]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(h)
        _set_tnr(r, size=10.5, bold=True)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.rows[r_i + 1].cells[c_i]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2.5)
            p.paragraph_format.space_after = Pt(2.5)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            _set_tnr(r, size=10, bold=False)
    _p(doc, "", space_before=0, space_after=4, line_spacing=1.0)


def main() -> None:
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    # ==================== COVER PAGE ====================
    _p(doc, "ACADEMIC CITY UNIVERSITY", size=16, bold=True,
       align=WD_ALIGN_PARAGRAPH.CENTER, space_before=12, space_after=4, line_spacing=1.2)
    _p(doc, "FACULTY OF COMPUTATIONAL SCIENCES AND INFORMATICS", size=12, bold=True,
       align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, line_spacing=1.2)

    if os.path.exists(LOGO_PATH):
        p_logo = _p(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, line_spacing=1.0)
        p_logo.add_run().add_picture(LOGO_PATH, width=Inches(1.65))

    _p(doc, "FINAL YEAR PROJECT PROPOSAL", size=13, bold=True,
       align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12, line_spacing=1.2)
    _p(doc, "INTERNMETRIC: AI-BASED EMPLOYABILITY ASSESSMENT AND INTERNSHIP RECOMMENDATION SYSTEM",
       size=15, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24, line_spacing=1.35)

    _p(doc, "Submitted By:", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6, line_spacing=1.2)
    _p(doc, "Kwame Agyeman Amankwah - 10022300171", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=3, line_spacing=1.2)
    _p(doc, "Richard Fiifi Homiah - 10022300081", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=3, line_spacing=1.2)
    _p(doc, "Reginald Justin Tetteh Nabrah - 10022300142", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, line_spacing=1.2)

    _p(doc, "Programme: Bachelor of Science in Computer Science", size=12,
       align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6, line_spacing=1.2)
    _p(doc, "Supervisor: Miss Ellen A. Abanga", size=12, bold=True,
       align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24, line_spacing=1.2)

    _p(doc, "A Project Proposal Submitted in Partial Fulfillment of the Requirements for the Award of the "
            "Degree of Bachelor of Science in Computer Science",
       size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, line_spacing=1.3)
    _p(doc, "December 2026", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0, line_spacing=1.2)

    # ==================== PROPOSAL BODY ====================
    _p(doc, "1. Project Summary", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
       space_before=0, space_after=5, line_spacing=1.3, page_break_before=True)
    _p(doc,
       "InternMetric is a web-based AI employability assessment and internship recommendation system built for "
       "all undergraduate students across the four faculties at Academic City University, Ghana (Computational "
       "Sciences and Informatics, Engineering, Business and Social Sciences, and Communication Arts and Sciences). "
       "Students upload their CV or enter academic and skill details, review detected workplace and faculty "
       "competencies, inspect clear skill-gap reports against real internship requirements, receive Academic City "
       "course recommendations, and explore ranked Ghanaian and international internships with transparent "
       "justifications. The system works as a practical decision-support companion to Academic City Career "
       "Services without replacing human guidance or claiming to predict hiring outcomes.")

    _h1(doc, "2. Background and Problem Statement")
    _p(doc,
       "Graduate employability depends on how well a student's academic training, practical skills, and work "
       "readiness match employer expectations, alongside wider labour market conditions (Iwara, 2025; Portocarrero "
       "Ramos et al., 2025). In Ghana, Omane-Adjekum (2026) highlights a noticeable gap between how graduates "
       "judge their own readiness and how employers rate their practical workplace skills. Internships help close "
       "this gap by giving students structured work experience before graduation (Al-Abri et al., 2024; "
       "Gutiérrez-Pulido & Orozco-Rodríguez, 2025).")
    _p(doc,
       "Although Academic City University already provides career guidance and employer links through its Career "
       "Services office (Academic City University, n.d.), undergraduates still lack a dedicated web tool that "
       "reads their CV, maps their experience onto standard employability skills, separates true skill gaps from "
       "skills simply left off the CV, and explains why specific internships fit their current academic level. "
       "Existing tools in the literature either focus on post-graduation employment prediction using foreign "
       "surveys (Haque et al., 2024; Nouib et al., 2025) or operate as opaque recommenders that rely on slow "
       "manual input or paid personality tests (Seesukong et al., 2024; Sarsenbay et al., 2025). InternMetric "
       "directly addresses this software gap for Academic City undergraduates.")

    _h1(doc, "3. Aim and Measurable Objectives")
    _p(doc,
       "The aim of this project is to design, implement, and technically verify InternMetric, a fully functional "
       "web-based system that helps all undergraduate students at Academic City University assess their "
       "employability readiness, detect competency gaps, and discover suitable Ghanaian and international "
       "internships with clear explanations.")
    _num_item(doc, "1.", "Competency Modeling and CV Extraction:",
              "Model 23 measurable competencies, 8 universal National Association of Colleges and Employers "
              "(NACE, 2024) Career Readiness Competencies and 15 multi-faculty skills across all four Academic City "
              "faculties, on a 0 to 4 scale, and parse PDF, DOCX, and TXT CVs in memory with quoted proof.")
    _num_item(doc, "2.", "Four-State Gap Checking and Course Guidance:",
              "Build a four-state requirement evaluator (MATCHED, GAP, NO_EVIDENCE, UNAVAILABLE) that avoids "
              "penalizing unrecorded skills as weaknesses, and link detected gaps to relevant Academic City "
              "undergraduate courses.")
    _num_item(doc, "3.", "Hybrid Ranking, Mobility Rules, and Technical Verification:",
              "Implement a hybrid ranker blending a transparent four-part rubric (75%) with a trained Gradient "
              "Boosting regressor (25%, targeting 5-fold cross-validation R² >= 0.90), enforce Ghanaian and "
              "sponsored international mobility rules, and achieve a 100% pass rate across automated software tests.")

    _h1(doc, "4. Research Questions")
    _num_item(doc, "1.", "System Design:",
              "How can universal NACE workplace competencies, multi-faculty undergraduate skills, and Ghanaian or "
              "international internship requirements be modeled and extracted from CVs inside one unified system?")
    _num_item(doc, "2.", "Matching Logic:",
              "How can student profiles be compared against internship criteria to identify confirmed skill gaps "
              "while separating unassessed profile items (NO_EVIDENCE) and missing employer fields (UNAVAILABLE)?")
    _num_item(doc, "3.", "Evaluation:",
              "How accurately does a combined rubric and machine learning ranker sort relevant internships, apply "
              "eligibility and sponsorship rules, and generate explanations verified through quantitative tests?")

    _h1(doc, "5. Scope and Limitations")
    _p(doc,
       "InternMetric targets all undergraduate students across Academic City University's four faculties (21 "
       "undergraduate programmes) and excludes postgraduate students. Core features include secure student "
       "authentication (PBKDF2 email/password and Google Sign-In), in-memory CV reading, human-in-the-loop skill "
       "confirmation, NACE radar and faculty skill dashboards, an Academic City course guide, 60 curated Ghanaian "
       "and international internships plus live public job feeds, international sponsorship filtering, four-state "
       "criterion breakdowns, and printable reports.")
    _p(doc,
       "No student surveys or interviews are conducted in Phase I. Evaluation relies on repeatable software "
       "engineering benchmarks: 13 automated unit and integration tests, synthetic multi-faculty student profiles, "
       "templated demo CVs, 5-fold cross-validation, and validation against real public resume and job-posting "
       "datasets. InternMetric does not automate hiring, submit applications on behalf of students, or claim to "
       "predict real-world employment outcomes, and excludes hardware, IoT, and robotics.")

    _h1(doc, "6. Proposed Methodology and System Architecture")
    _p(doc,
       "The project follows an iterative software engineering methodology structured into a three-tier web "
       "application. The frontend uses clean HTML5, flat CSS3 (Academic City red, white, and charcoal styling), "
       "and vanilla JavaScript. The backend runs on a multi-threaded Python HTTP/JSON server (app.py) organized "
       "into modular engine components for CV parsing (pypdf and DOCX XML), four-state matching, TF-IDF semantic "
       "similarity, scikit-learn Gradient Boosting regression, course advising, live job-feed ingestion, and "
       "authentication. Local persistence uses SQLite (upgradable to PostgreSQL in Phase II), with cloud hosting "
       "configured on Render via GitHub. Following the NIST AI Risk Management Framework (Tabassi, 2023), uploaded "
       "CVs are processed strictly in memory so private files and contact details are never written to disk.")

    _h1(doc, "7. Project Work Plan and Deliverables")
    _add_bw_table(
        doc,
        ["Phase", "Timeline", "Key Activities", "Expected Deliverable"],
        [
            ["Phase I - Design & Core Build", "Oct – Nov 2026",
             "Requirements, 23-skill taxonomy, CV parser, 4-state matcher, hybrid ML ranker, UI portal",
             "Working InternMetric web system & Chapters 1–3"],
            ["Phase I - Testing & Defense", "Nov – Dec 2026",
             "13 automated unit tests, 5-fold CV benchmark, public dataset checks, Render cloud deployment",
             "Phase I Thesis (Ch. 1–5), Defense Slides & Live Demo"],
            ["Phase II - Campus Readiness", "Jan – Mar 2027",
             "Migrate storage to managed PostgreSQL, integrate Career Services postings, refine UI",
             "Production-ready multi-faculty web portal"],
            ["Phase II - Pilot & Final Thesis", "Apr – May 2027",
             "Approved campus pilot evaluation across all 4 faculties, final thesis review & submission",
             "Final Bound Thesis & Deployed University System"],
        ],
    )

    _h1(doc, "8. Expected Outcomes and Significance")
    _p(doc,
       "Upon completion, InternMetric will provide Academic City University undergraduates across all four "
       "faculties with a clear, transparent way to evaluate their CVs before applying for internships, identify "
       "specific Academic City courses that close skill gaps, and focus on realistic Ghanaian, Global Remote, or "
       "Fully Sponsored international opportunities. For Career Services, the tool helps students arrive at "
       "advising sessions better prepared while keeping every career decision in human hands (Manganello et al., "
       "2025; Tang et al., 2025).")

    _h1(doc, "9. References")
    refs = [
        "Academic City University. (n.d.). Career services. Retrieved October 20, 2026, from https://acity.edu.gh/student-life/career-services/",
        "Al-Abri, M., Denman, C., Al Alawi, M., & Al Ajmi, M. (2024). Enhancing employability through university-industry linkages: Omani engineering students’ perspectives of the Eidaad internship programme. Humanities and Social Sciences Communications, 11, Article 565. https://doi.org/10.1057/s41599-024-02779-y",
        "Gutiérrez-Pulido, H., & Orozco-Rodríguez, C. (2025). The contribution of professional internships to the academic development of engineering and science students: A case study. Frontiers in Education, 10, Article 1563361. https://doi.org/10.3389/feduc.2025.1563361",
        "Haque, R., Quek, A., Ting, C.-Y., Goh, H.-N., & Hasan, M. R. (2024). Classification techniques using machine learning for graduate student employability predictions. International Journal on Advanced Science, Engineering and Information Technology, 14(1), 45–56. https://doi.org/10.18517/ijaseit.14.1.19549",
        "Iwara, I. O. (2025). Graduate employability in Africa: Reimagining rural-based entrepreneurial university paradigm. Sustainability, 17(10), Article 4628. https://doi.org/10.3390/su17104628",
        "Manganello, F., Rasca, E., Villa, A., Maddalena, A., & Boccuzzi, G. (2025). Machine learning for post-diploma educational and career guidance: A scoping review in AI-driven decision support systems. Frontiers in Education, 10, Article 1578979. https://doi.org/10.3389/feduc.2025.1578979",
        "National Association of Colleges and Employers. (2024). Career readiness competencies: Competencies for a career-ready workforce [PDF]. https://www.naceweb.org/docs/default-source/default-document-library/2024/resources/nace-career-readiness-competencies-revised-apr-2024.pdf",
        "Nouib, H., Qadech, H., Benatiya Andaloussi, M., Chowdhury, S. J., & Moumen, A. (2025). Predicting graduate employability using hybrid AHP-TOPSIS and machine learning: A Moroccan case study. Technologies, 13(9), Article 385. https://doi.org/10.3390/technologies13090385",
        "Omane-Adjekum, C. (2026). Employability and work performance of accounting education graduates in Ghana. Discover Education, 5, Article 132. https://doi.org/10.1007/s44217-026-01163-z",
        "Portocarrero Ramos, H. C., Campos Trigoso, J. A., Cruz Caro, O., Reina Marín, Y., Maicelo Guevara, J. L., Sánchez Bardales, E., & Chávez Santos, R. (2025). Career paths and university education: Factors that determine the employment status of university graduates. Frontiers in Education, 10, Article 1664249. https://doi.org/10.3389/feduc.2025.1664249",
        "Sarsenbay, S., Kabdiyev, A., Varlamis, I., Sardianos, C., Turan, C., Razhametov, B., & Kazym, Y. (2025). Generating job recommendations based on user personality and Gallup tests. Algorithms, 18(5), Article 275. https://doi.org/10.3390/a18050275",
        "Seesukong, S., Angskun, T., Keandoungchun, N., Thippongtorn, A., & Angskun, J. (2024). CARIA: A personalized career recommender based on individual competency similarity measure. International Journal of Information and Communication Technology Education, 20(1), 1–24. https://doi.org/10.4018/IJICTE.356499",
        "Tabassi, E. (2023). Artificial intelligence risk management framework (AI RMF 1.0) (NIST AI 100-1). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.AI.100-1",
        "Tang, F., Zhu, R., Yao, F., Wang, J., Luo, L., & Li, B. (2025). Explainable person–job recommendations: Challenges, approaches, and comparative analysis. Frontiers in Artificial Intelligence, 8, Article 1660548. https://doi.org/10.3389/frai.2025.1660548",
    ]
    for ref in refs:
        _p(doc, ref, size=11, align=WD_ALIGN_PARAGRAPH.LEFT,
           space_before=0, space_after=6, line_spacing=1.35,
           left_indent=0.5, first_indent=-0.5)

    # ==================== APPROVAL SIGN-OFF ====================
    _h1(doc, "10. Project Approval and Signatures")
    _add_bw_table(
        doc,
        ["Name", "Role / Index Number", "Signature", "Date"],
        [
            ["Kwame Agyeman Amankwah", "Student (10022300171)", "", ""],
            ["Richard Fiifi Homiah", "Student (10022300081)", "", ""],
            ["Reginald Justin Tetteh Nabrah", "Student (10022300142)", "", ""],
            ["Miss Ellen A. Abanga", "Project Supervisor", "", ""],
        ],
    )

    doc.save(OUT_DOCX)
    print(f"Created Academic City Project Proposal: {OUT_DOCX}")


if __name__ == "__main__":
    main()
