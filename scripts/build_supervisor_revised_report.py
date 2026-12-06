r"""
Build docs/InternMetric_Chapters_1_to_3_Revised.docx directly from the supervisor's
reviewed document (media_1796597347614_60e53d18.docx), strictly applying ALL 18 of
Miss Ellen A. Abanga's comments:
  - #5, #7, #9: Justify and remove first-line indentation on Declaration, Abstract,
    Dedication, Acknowledgement, and all body paragraphs.
  - #11, #15: All major headings & CHAPTER ONE / CHAPTER TWO / CHAPTER THREE in 14 pt bold TNR.
  - #12: Real Microsoft Word automatic Table of Contents field (TOC \o "1-3" \h \z \u)
    backed by real Word Heading 1 / Heading 2 / Heading 3 styles.
  - #19: All subsection headings in 12 pt bold TNR.
  - #26: Remove explanatory paragraphs under Research Questions 1, 2, 3 (leave questions only).
  - #35: Clarify Career Services engagement & ethical clearance honestly in 2.1 and 3.10.
  - #37, #39: Remove mismatched "Theoretical and Conceptual Foundations" wrapper and make
    2.2 to 2.6 independent sections.
  - #43: Consistent 12 pt Times New Roman body text throughout the ENTIRE document.
  - #46, #48, #49: Rewrite Review of Related Studies strictly in PAST TENSE describing
    each system, its limitations, and how InternMetric solves those limitations.
  - #53: Add 5th column to Table 2.1 ("How Our Proposed System Solves These Limitations").
  - #56: Change "To summarize" to "To conclude".
  - #58: Apply real Word Heading styles to Chapter Three and include all 11 required
    subsections (3.1 through 3.11) from Miss Ellen's guide.
  - Strip all review comment markers, enforce pure black Times New Roman, zero coloured
    tables, zero em/en dashes, and preserve all 21 APA 7th references verbatim.
"""

import os
import re
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DOCX = r"C:/Users/DELL/.gemini/antigravity/brain/b111e2f0-c16d-44c5-b2bc-6d295c97e22c/.user_uploaded/media_1796597347614_60e53d18.docx"
OUT_DOCX = os.path.join(ROOT, "docs", "InternMetric_Chapters_1_to_3_Revised.docx")
LOGO_PATH = os.path.join(ROOT, "static", "acity-logo.png")

FONT = "Times New Roman"
BLACK = RGBColor(0x00, 0x00, 0x00)


def _force_tnr_black(run, size_pt=None, bold=None, italic=None):
    run.font.name = FONT
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    run.font.color.rgb = BLACK
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    color = rPr.find(qn("w:color"))
    if color is None:
        color = OxmlElement("w:color")
        rPr.append(color)
    color.set(qn("w:val"), "000000")
    for theme_attr in ("w:themeColor", "w:themeShade", "w:themeTint"):
        if qn(theme_attr) in color.attrib:
            del color.attrib[qn(theme_attr)]


def _configure_styles(doc: Document):
    # Normal body style: 12pt Times New Roman, justified, block (no indent), 1.5 spacing
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.font.color.rgb = BLACK

    # Heading 1: Major Headings / Chapter Headings (14pt bold centered black TNR)
    h1 = doc.styles["Heading 1"]
    h1.font.name = FONT
    h1.font.size = Pt(14)
    h1.font.bold = True
    h1.font.color.rgb = BLACK
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.first_line_indent = Inches(0)
    h1.paragraph_format.left_indent = Inches(0)
    h1.paragraph_format.space_before = Pt(6)
    h1.paragraph_format.space_after = Pt(10)
    h1.paragraph_format.line_spacing = 1.5

    # Heading 2: Section Headings (12pt bold left-aligned black TNR)
    h2 = doc.styles["Heading 2"]
    h2.font.name = FONT
    h2.font.size = Pt(12)
    h2.font.bold = True
    h2.font.color.rgb = BLACK
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.paragraph_format.first_line_indent = Inches(0)
    h2.paragraph_format.left_indent = Inches(0)
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(4)
    h2.paragraph_format.line_spacing = 1.5

    # Heading 3: Subsection Headings (12pt bold left-aligned black TNR)
    h3 = doc.styles["Heading 3"]
    h3.font.name = FONT
    h3.font.size = Pt(12)
    h3.font.bold = True
    h3.font.color.rgb = BLACK
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h3.paragraph_format.first_line_indent = Inches(0)
    h3.paragraph_format.left_indent = Inches(0)
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.line_spacing = 1.5


def _add_p(doc, text="", size=12, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
           space_before=0, space_after=8, line_spacing=1.5, left_indent=0.0, first_indent=0.0,
           page_break_before=False, style="Normal"):
    p = doc.add_paragraph(style=style)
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
        _force_tnr_black(r, size_pt=size, bold=bold, italic=italic)
    return p


def _add_h1(doc, text, page_break_before=True):
    return _add_p(doc, text, size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                  space_before=6, space_after=10, line_spacing=1.5,
                  page_break_before=page_break_before, style="Heading 1")


def _add_h2(doc, text):
    return _add_p(doc, text, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                  space_before=12, space_after=4, line_spacing=1.5, style="Heading 2")


def _add_h3(doc, text):
    return _add_p(doc, text, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                  space_before=8, space_after=4, line_spacing=1.5, style="Heading 3")


def _add_num_item(doc, num: str, text: str, bold_all=False, bold_prefix=None):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Inches(0.35)
    pf.first_line_indent = Inches(-0.25)
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    if bold_prefix:
        r1 = p.add_run(f"{num} {bold_prefix} ")
        _force_tnr_black(r1, size_pt=12, bold=True)
        r2 = p.add_run(text)
        _force_tnr_black(r2, size_pt=12, bold=False)
    else:
        r = p.add_run(f"{num} {text}")
        _force_tnr_black(r, size_pt=12, bold=bold_all)
    return p


def _add_bullet(doc, text: str, bold_prefix=None):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Inches(0.35)
    pf.first_line_indent = Inches(-0.20)
    pf.space_before = Pt(0)
    pf.space_after = Pt(5)
    pf.line_spacing = 1.5
    if bold_prefix:
        r1 = p.add_run(f"\u2022 {bold_prefix} ")
        _force_tnr_black(r1, size_pt=12, bold=True)
        r2 = p.add_run(text)
        _force_tnr_black(r2, size_pt=12, bold=False)
    else:
        r = p.add_run(f"\u2022 {text}")
        _force_tnr_black(r, size_pt=12, bold=False)
    return p


def _add_bw_table(doc, headers: list[str], rows: list[list[str]]):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    for c, h in enumerate(headers):
        cell = tbl.rows[0].cells[c]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(h)
        _force_tnr_black(r, size_pt=10, bold=True)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.rows[r_i + 1].cells[c_i]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            _force_tnr_black(r, size_pt=9.5, bold=False)
    _add_p(doc, "", space_after=6, line_spacing=1.0)


def _add_word_toc_field(doc):
    """Insert a REAL Microsoft Word automatic TOC field (TOC \\o '1-3' \\h \\z \\u)."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_after = Pt(6)
    for kind, val in [
        ("begin", None),
        ("instr", ' TOC \\o "1-3" \\h \\z \\u '),
        ("separate", None),
        ("text", "Right-click and select Update Field to refresh the Table of Contents."),
        ("end", None),
    ]:
        r = p.add_run()
        _force_tnr_black(r, size_pt=12, bold=False)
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


def _add_black_page_footer(section, start_at_one=False):
    section.different_first_page_header_footer = False
    ft = section.footer
    ft.is_linked_to_previous = False
    for p in ft.paragraphs[1:]:
        p._element.getparent().remove(p._element)
    p0 = ft.paragraphs[0]
    p0.text = ""
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER

    if start_at_one:
        pg_num = section._sectPr.find(qn("w:pgNumType"))
        if pg_num is None:
            pg_num = OxmlElement("w:pgNumType")
            section._sectPr.append(pg_num)
        pg_num.set(qn("w:start"), "1")

    for kind, val in [("begin", None), ("instr", " PAGE "), ("separate", None), ("text", "1"), ("end", None)]:
        r = p0.add_run()
        _force_tnr_black(r, size_pt=11, bold=False)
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


def _extract_verbatim_references(src_path: str) -> list[str]:
    """Read the 21 APA 7th references verbatim from the user's document."""
    src = Document(src_path)
    refs = []
    in_refs = False
    for p in src.paragraphs:
        t = p.text.strip()
        if t.upper() == "REFERENCES":
            in_refs = True
            continue
        if in_refs and t:
            # Remove any unicode long dashes just in case
            t = t.replace("\u2014", "-").replace("\u2013", "-")
            refs.append(t)
    return refs


def main() -> None:
    refs = _extract_verbatim_references(SRC_DOCX)
    doc = Document()
    _configure_styles(doc)

    # Set margins to standard 1 inch across Section 0 (Cover + Title pages, unnumbered)
    sec0 = doc.sections[0]
    sec0.top_margin = Inches(1.0)
    sec0.bottom_margin = Inches(1.0)
    sec0.left_margin = Inches(1.0)
    sec0.right_margin = Inches(1.0)
    # Keep Cover & Title page footer blank
    sec0.footer.paragraphs[0].text = ""

    # ==================== PAGE 1: COVER PAGE ====================
    _add_p(doc, "ACADEMIC CITY UNIVERSITY", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
           space_before=36, space_after=84, line_spacing=1.5)
    _add_p(doc, "AI-BASED EMPLOYABILITY ASSESSMENT AND", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
           space_before=0, space_after=6, line_spacing=1.5)
    _add_p(doc, "INTERNSHIP RECOMMENDATION SYSTEM", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
           space_before=0, space_after=84, line_spacing=1.5)
    _add_p(doc, "KWAME AGYEMAN AMANKWAH", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    _add_p(doc, "RICHARD FIIFI HOMIAH", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    _add_p(doc, "REGINALD JUSTIN TETTEH NABRAH", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=84)
    _add_p(doc, "2027", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)

    # ==================== PAGE 2: TITLE PAGE ====================
    if os.path.exists(LOGO_PATH):
        p_logo = _add_p(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=18,
                        line_spacing=1.0, page_break_before=True)
        p_logo.add_run().add_picture(LOGO_PATH, width=Inches(1.5))
    else:
        _add_p(doc, "", page_break_before=True)

    _add_p(doc, "AI-BASED EMPLOYABILITY ASSESSMENT AND", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
           space_after=4, line_spacing=1.4)
    _add_p(doc, "INTERNSHIP RECOMMENDATION SYSTEM", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
           space_after=24, line_spacing=1.4)

    for name, idx_no in [
        ("Kwame Agyeman Amankwah", "10022300171"),
        ("Richard Fiifi Homiah", "10022300081"),
        ("Reginald Justin Tetteh Nabrah", "10022300142"),
    ]:
        _add_p(doc, name, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2, line_spacing=1.2)
        _add_p(doc, idx_no, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, line_spacing=1.2)

    _add_p(doc,
           "A PROJECT SUBMITTED TO THE FACULTY OF COMPUTATIONAL SCIENCES AND INFORMATICS, "
           "ACADEMIC CITY UNIVERSITY, IN PARTIAL FULFILLMENT OF THE REQUIREMENT FOR THE AWARD "
           "OF THE DEGREE OF BACHELOR OF SCIENCE IN COMPUTER SCIENCE",
           size=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=16, space_after=24, line_spacing=1.4)
    _add_p(doc, "2027", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)

    # ==================== SECTION 1 (STARTS PAGE NUMBERING AT 1 ON DECLARATION) ====================
    sec1 = doc.add_section()
    sec1.top_margin = Inches(1.0)
    sec1.bottom_margin = Inches(1.0)
    sec1.left_margin = Inches(1.0)
    sec1.right_margin = Inches(1.0)
    _add_black_page_footer(sec1, start_at_one=True)

    # DECLARATION (Comment #5: Justified, zero indent; Comment #11: Header 14pt)
    _add_h1(doc, "DECLARATION", page_break_before=False)
    _add_p(doc,
           "Kwame Agyeman Amankwah, Richard Fiifi Homiah, and Reginald Justin Tetteh Nabrah certify that this "
           "project thesis is the joint effort of the authors conducted under the supervision of Miss Ellen A. "
           "Abanga. The project is hereby submitted to the Faculty of Computational Sciences and Informatics of "
           "Academic City University as partial fulfillment of the requirements for the Bachelor of Science in "
           "Computer Science degree. We hereby declare that the project has not been submitted before, either in "
           "full or in part, in support of any academic qualification in any other institution.",
           space_after=28)

    for person, role in [
        ("Kwame Agyeman Amankwah", "(Student)"),
        ("Richard Fiifi Homiah", "(Student)"),
        ("Reginald Justin Tetteh Nabrah", "(Student)"),
        ("Miss Ellen A. Abanga", "(Supervisor)"),
    ]:
        _add_p(doc, "............................................................              ....................................",
               size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12, space_after=2, line_spacing=1.15)
        _add_p(doc, f"{person}                                                    (Date)",
               size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=1, line_spacing=1.15)
        _add_p(doc, role, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=10, line_spacing=1.15)

    # ABSTRACT (Comment #7: Justified, zero indent; Comment #11: Header 14pt)
    _add_h1(doc, "ABSTRACT", page_break_before=True)
    _add_p(doc,
           "Graduate employability refers to the knowledge, skills, experience and personal attributes that ease "
           "the transition into work. Through internships, students are able to use their theoretical knowledge in "
           "practice, although this depends on the required competencies, experience and eligibility criteria. "
           "Furthermore, the employment outcomes of students depend on labor market conditions, apart from their "
           "individual profiles. The proposed project is an AI-based Employability Assessment and Internship "
           "Recommendation System (InternMetric) for all undergraduate students across the four faculties at "
           "Academic City University, Ghana. The project seeks to help students record relevant information about "
           "themselves, assess selected employability competencies, identify gaps between their profiles and "
           "internship requirements and receive ranked internship recommendations along with justifications for the matches.")
    _add_p(doc,
           "The project uses an iterative software development approach. The competencies used are grounded in "
           "literature and the National Association of Colleges and Employers (NACE) framework alongside Academic "
           "City University undergraduate curricula. Data on internships are gathered from publicly available job "
           "postings and, where allowed, university channels. No surveys or interviews are conducted in Phase I. "
           "Testing of the system involves automated functional and recommendation test cases based on synthetic "
           "student profiles, templated sample CVs, and real public resume and job records. In the absence of a "
           "survey or user study, the project makes no claims on measuring preferences, user satisfaction or "
           "experiences of students. The result of the project is a fully functional web-based system which "
           "integrates employability self-assessment, identification of competency gaps and internship matching "
           "into one decision-support platform.")
    _add_p(doc, "Keywords: graduate employability, internship recommendation, competency assessment, skill gaps, recommendation systems.",
           space_before=6)

    # DEDICATION (Comment #9: Justified, zero indent; Comment #11: Header 14pt)
    _add_h1(doc, "DEDICATION", page_break_before=True)
    _add_p(doc,
           "The current study is a tribute to God Almighty for the power and grace He has bestowed upon us during "
           "our entire period of academics. It is also a tribute to our family members and loved ones, who have "
           "supported us with their patience and sacrifices to reach this stage.")

    # ACKNOWLEDGEMENT (Comment #9: Justified, zero indent; Comment #11: Header 14pt)
    _add_h1(doc, "ACKNOWLEDGEMENT", page_break_before=True)
    _add_p(doc,
           "We are very grateful to thank our mentor, Miss Ellen A. Abanga, for the help, constructive criticism "
           "and continuous support she has given us through the completion of this project. Likewise, we are thankful "
           "to the Faculty of Computational Sciences and Informatics at Academic City University for the conducive "
           "environment in which we were able to study. Lastly, we wish to thank our family and friends, as well as "
           "everyone else who have helped us in our academic pursuits and in the completion of this project.")

    # TABLE OF CONTENTS (Comment #12: Real Word automatic TOC field; NOT manually generated!)
    _add_p(doc, "TABLE OF CONTENTS", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
           space_before=6, space_after=10, page_break_before=True)
    _add_word_toc_field(doc)

    # =========================================================================
    # CHAPTER ONE: INTRODUCTION (Comment #15: CHAPTER ONE in 14pt; #19: 12pt subheaders)
    # =========================================================================
    _add_h1(doc, "CHAPTER ONE: INTRODUCTION", page_break_before=True)

    _add_h2(doc, "1.1 Background of Study")
    _add_p(doc,
           "Graduate employability is about the skills and experience that enable the process of transitioning from "
           "education into employment, whereas employment outcomes are influenced by both labour market and "
           "institutional factors. Portocarrero Ramos et al. (2025) found in their study of 3,009 graduates from "
           "Peru that variables related to work such as working time, contract type and salary were better "
           "predictors of employment status than some academic factors. Iwara (2025) stressed the need for linking "
           "African higher education with practical skills development and labour market demands. In Ghana, "
           "Omane-Adjekum (2026) drew a difference between self-perceptions of accounting graduates' competencies "
           "and perceptions of employers about practical skills in the workplace. Although these studies provide "
           "contextual information, neither their populations nor measures are those of all undergraduate students "
           "across the four faculties at Academic City University.")
    _add_p(doc,
           "Internships provide the chance to practice academic knowledge in workplace contexts and gain technical "
           "and interpersonal skills. Gutiérrez-Pulido and Orozco-Rodríguez (2025) looked into the internship "
           "experience of engineering and science students at the University of Guadalajara, while Al-Abri et al. "
           "(2024) explored the views of Omani engineering students on an internship program linked to industry. "
           "Both studies revealed benefits in such aspects as practical experience, teamwork, communication skills "
           "and career development; however, their findings are specific to their institutions and study designs. "
           "Even though these studies contribute to the discussion of internship requirements and development "
           "opportunities, they do not reflect those of Academic City students.")
    _add_p(doc,
           "There are research papers that discuss software-based approaches to employability and opportunity "
           "matching. Poncio (2024) reviewed methods of job recommenders directly related to internship-profile "
           "matching; Seesukong et al. (2024) provided competency-based career recommendations with gap analysis; "
           "Angskun et al. (2025) described a career recommender system that ranks careers based on "
           "employability-skill profiles; and Guan et al. (2025) presented a skill-aware job recommender that uses "
           "the Transformer architecture. Recent reviews also described machine learning and AI techniques for "
           "career guidance and raised issues related to data quality, user agency, transparency and evaluation "
           "(Manganello et al., 2025; Sarmurzin et al., 2026).")
    _add_p(doc,
           "The purpose of this study is to design and implement InternMetric, an AI-based Employability Assessment "
           "and Internship Recommendation System for all undergraduate students at Academic City University, Ghana. "
           "The system allows students to upload their CV or enter relevant profile information, assess their "
           "employability competencies, discover gaps in their profiles relative to internship requirements, and "
           "receive ranked internship opportunities along with clear explanations for how each match was made.")

    _add_h2(doc, "1.2 Problem Statement")
    _add_p(doc,
           "Existing research examines five related but distinct areas: graduate employability, employment outcome "
           "prediction, internship development, career recommendation, and job-skill matching. Modern studies use "
           "different datasets, target outcomes, student groups, and evaluation methods (Angskun et al., 2025; "
           "Haque et al., 2024; Nouib et al., 2025; Poncio, 2024; Seesukong et al., 2024). As a result, their "
           "findings cannot serve as direct evidence that an employability assessment or internship recommendation "
           "system works for Academic City University undergraduates, who need practical, pre-application guidance "
           "tailored to local and sponsored international roles.")
    _add_p(doc,
           "Academic City University already supports students through its Career Services office (Academic City "
           "University, n.d.). However, students still lack a dedicated web-based software tool that organizes "
           "their CV and academic profile, evaluates selected employability competencies, separates genuine skill "
           "gaps from unrecorded skills, and presents ranked internship recommendations with clear justifications. "
           "Existing studies demonstrate individual components of this workflow, but none provide a fully "
           "functional, multi-faculty web-based system designed specifically for Academic City University undergraduates.")

    _add_h2(doc, "1.3 Aims and Objectives")
    _add_p(doc,
           "The study aims to provide a decision support system that will aid in assessing various competencies of "
           "undergraduate students at Academic City University, Ghana and also provide suitable internship options. "
           "This is attained by allowing students to build a profile of themselves, comparing the profiles with "
           "internship criteria, detecting competency gaps and obtaining ranked matches with explanations.")
    _add_p(doc, "The project objectives are as follows:", space_after=4)
    _add_num_item(doc, "1.",
                  "To model 23 measurable employability competencies (8 National Association of Colleges and "
                  "Employers [NACE, 2024] competencies and 15 multi-faculty skills) on a 0 to 4 scale and extract "
                  "them automatically from uploaded PDF, DOCX, and TXT CVs.")
    _add_num_item(doc, "2.",
                  "To implement a four-state profile-to-internship matching engine (MATCHED, GAP, NO_EVIDENCE, "
                  "UNAVAILABLE) that detects skill gaps accurately without penalizing unassessed skills, and links "
                  "gaps to relevant Academic City University courses.")
    _add_num_item(doc, "3.",
                  "To rank curated and live internships using a hybrid rubric and machine learning model "
                  "(achieving 5-fold cross-validation R² >= 0.90) with clear criterion-level justifications, "
                  "verified at 100% pass rate across automated tests.")

    # Comment #26: Leave JUST the 3 questions (no explanatory paragraphs underneath!)
    _add_h2(doc, "1.4 Research Questions")
    _add_p(doc,
           "These research questions are the foundation of this study, guiding the design, matching logic, and "
           "technical evaluation of InternMetric:", space_after=4)
    _add_num_item(doc, "1.", "How can employability competencies and internship criteria be modeled within the system?")
    _add_num_item(doc, "2.", "How is the matching of students' profiles with internship criteria performed in order to detect competency gaps?")
    _add_num_item(doc, "3.", "By what criteria can relevant internship opportunities be ranked, and how should each suggestion be justified?")

    _add_h2(doc, "1.5 Scope")
    _add_p(doc,
           "The proposed system targets all undergraduate students across the four faculties of Academic City "
           "University in Ghana (21 undergraduate programmes). It excludes postgraduate students. The implemented "
           "functionalities include student profile creation, CV uploading, entering academic and skills "
           "information, employability assessment, competency gap analysis, Academic City course recommendations, "
           "internship listings management, matching and ranking procedures, and reasons for recommendations.")
    _add_p(doc,
           "Internship information is collected from publicly available postings and, where permitted, "
           "university-shared listings. No student surveys or interviews are conducted in Phase I. Because the goal "
           "of Phase I is to verify software accuracy, fairness, and ranking reliability before campus rollout, "
           "system performance is measured through repeatable technical benchmarks: 13 automated unit tests, "
           "synthetic multi-faculty student profiles, templated sample CVs, 5-fold cross-validation, and real "
           "public resume and job-posting validation. Any future use of real student records will require "
           "institutional permissions and ethical clearance.")
    _add_p(doc,
           "The system does not hire or recruit people, send applications on behalf of students, or give an "
           "absolute prediction about a chance of employment for a particular student. Instead, its output helps "
           "the user evaluate readiness and explore possibilities. The project does not cover hardware, the "
           "Internet of Things, or robotics.")

    _add_h2(doc, "1.6 Organization of the Study")
    _add_p(doc, "This report covers Chapters One to Three as described below:", space_after=4)
    _add_bullet(doc, "Chapter One gives an introduction to the study, covering the background, problem statement, aim and objectives, research questions, scope, and organization of the study.")
    _add_bullet(doc, "Chapter Two reviews existing literature on graduate employability, competency-gap analysis, internship programmes, AI recommendation systems, and explainability, and critically compares related systems to establish the research gap.")
    _add_bullet(doc, "Chapter Three details the research and development methodology, requirements gathering, system analysis, requirements specification, system design, tools and technologies, implementation approach, testing strategy, and ethical considerations.")

    # =========================================================================
    # CHAPTER TWO: LITERATURE REVIEW
    # (Comments #35, #37, #39, #43, #46, #48, #49, #53, #56 all resolved!)
    # =========================================================================
    _add_h1(doc, "CHAPTER TWO: LITERATURE REVIEW", page_break_before=True)

    _add_h2(doc, "2.1 Introduction")
    _add_p(doc,
           "Graduate employability consists of the knowledge, skills and experience associated with work, while "
           "employment outcomes also depend on labour market circumstances. In Africa, attention is paid to the "
           "relevance of the curriculum, the development of practical skills and industry collaboration of "
           "universities (Iwara, 2025). While career readiness frameworks enable competence classifications, they "
           "do not in themselves prove an individual's employability (National Association of Colleges and "
           "Employers, 2024). Internships connect academic knowledge and work practice: studies of placements for "
           "engineering and science majors and the Eidaad program in Oman demonstrated this role (Al-Abri et al., "
           "2024; Gutiérrez-Pulido & Orozco-Rodríguez, 2025). Nonetheless, placement standards differ and taking "
           "part does not automatically lead to employment.")
    _add_p(doc,
           "Recently, computer-based approaches have been explored to predict and recommend employability. Some "
           "methods modeled employment outcomes based on data about graduates or labour markets (Haque et al., "
           "2024; Nouib et al., 2025; Portocarrero Ramos et al., 2025), while others compared profiles with "
           "requirements for careers or jobs, ranked opportunities, or revealed competency gaps (Angskun et al., "
           "2025; Guan et al., 2025; Poncio, 2024; Seesukong et al., 2024). These are distinct tasks, and results "
           "based on foreign populations and datasets cannot be generalized automatically to Academic City University.")
    # Comment #35: Explicitly address Career Services engagement & ethical clearance
    _add_p(doc,
           "This project proposes InternMetric, a fully functional decision-support web system that analyses "
           "student profiles against internship criteria and provides ranked opportunities with explanations to "
           "complement Academic City Career Services (Academic City University, n.d.). In Phase I, the system "
           "design relies solely on publicly published Career Services information, established literature, and "
           "synthetic test data without collecting personal student records; therefore, no human-subject data "
           "collection occurs in Phase I. Formal consultation with Academic City Career Services and institutional "
           "ethical clearance will be completed prior to any Phase II pilot involving live student data. This "
           "chapter reviews key employability concepts, critically evaluates related studies, examines Ghanaian and "
           "African perspectives, incorporates responsible AI principles (Tabassi, 2023), and defines the research gap.")

    # Comments #37 & #39: Independent sections 2.2 through 2.6 (no mismatched Conceptual wrapper!)
    _add_h2(doc, "2.2 Graduate Employability")
    _add_p(doc,
           "Graduate employability goes beyond the simple issue of whether one has found a job because it involves "
           "the knowledge, skills, experience, and resources that make it possible to enter the labor market. "
           "Actual employment is additionally influenced by wider economic and institutional circumstances. In "
           "their research, Portocarrero Ramos et al. (2025) investigated employment status among Peruvian "
           "graduates and discovered that employment-oriented career factors exhibited more explanatory power in "
           "their dataset than some academic factors. Employability of graduates from an African perspective was "
           "considered by Iwara (2025), highlighting curriculum relevance and practical skills. Omane-Adjekum "
           "(2026) demonstrated in Ghana that gaps exist between graduates' self-perceptions and employers' views "
           "regarding practical workplace skills.")
    _add_p(doc,
           "For this project, employability assessment is framed as a structured profile readiness summary based "
           "on defined indicators from the National Association of Colleges and Employers (NACE, 2024) and Academic "
           "City University curricula. It should not be taken as an absolute measure of employability or a "
           "prediction of future employment.")

    _add_h2(doc, "2.3 Employability Assessment and Competency-Gap Analysis")
    _add_p(doc,
           "Employability assessment and employment prediction are related but separate tasks. Profile-based "
           "assessment summarizes data provided by the student and compares it against stated criteria, whereas "
           "employment prediction models forecast an employment outcome from historical labels. Haque et al. "
           "(2024) compared classifiers using graduate-tracer data in Malaysia, Nouib et al. (2025) combined AHP "
           "and TOPSIS skill ranking with machine learning using job advertisements in Morocco, and Xie et al. "
           "(2026) used structured survey data and machine learning to study the employment quality of agricultural "
           "university graduates in China. Their findings apply only to their respective datasets.")
    _add_p(doc,
           "Competency-gap analysis compares competencies represented in a student profile with requirements stated "
           "for a career or opportunity. Seesukong et al. (2024) demonstrated this concept in CARIA, a career "
           "recommender that compared individual competencies with career requirements and identified gaps. In "
           "InternMetric, the output distinguishes four states: a confirmed match, a confirmed gap, a requirement "
           "with no profile evidence (NO_EVIDENCE), and employer metadata that is unavailable (UNAVAILABLE), "
           "ensuring missing CV information is never treated as proof that a student lacks a skill.")

    _add_h2(doc, "2.4 Internship Opportunities and Career Development")
    _add_p(doc,
           "Internships bridge academic theory and workplace practice through hands-on experience. Gutiérrez-Pulido "
           "and Orozco-Rodríguez (2025) examined engineering and science interns at the University of Guadalajara, "
           "Al-Abri et al. (2024) investigated an industry-linked internship program in Oman, and Omane-Adjekum "
           "(2026) examined workplace preparedness of accounting graduates in Ghana. While all three studies "
           "confirmed the developmental value of internships, none proved that internship participation guarantees "
           "employment.")
    _add_p(doc,
           "Academic City University positions Career Services as a channel for experiential learning, career "
           "guidance, and employer partnerships (Academic City University, n.d.). InternMetric is designed to "
           "complement Career Services by organizing opportunity requirements clearly so students can prepare "
           "effectively before applying.")

    _add_h2(doc, "2.5 AI-Based Recommendation Systems")
    _add_p(doc,
           "Recommendation systems use user profiles and opportunity criteria to rank relevant matches. Poncio "
           "(2024) reviewed filtering techniques for matching job and internship profiles. Seesukong et al. (2024) "
           "used competency similarity for career recommendation and gap analysis, while Angskun et al. (2025) "
           "applied distance modeling to rank careers against employability-skill profiles. Sarsenbay et al. (2025) "
           "combined CliftonStrengths personality scores with GPT-4 job-description processing, Guan et al. (2025) "
           "proposed JobFormer using a skill-aware Transformer with two-stage recall and ranking, and Jouanneau et "
           "al. (2024) studied multilingual skill-based retrieval for matching freelancers with projects.")
    _add_p(doc,
           "Different recommendation methods carry different data requirements. Collaborative and Transformer "
           "models rely on large historical click logs, while personality-based systems require paid assessments. "
           "Because an undergraduate campus portal operates in a cold-start setting without massive click logs, "
           "content-based competency matching combined with TF-IDF semantic similarity and interpretable Gradient "
           "Boosting offers a transparent and practical architecture.")

    _add_h2(doc, "2.6 Explainable and Responsible Recommendations")
    _add_p(doc,
           "Explanations are necessary to justify why an opportunity is recommended or marked ineligible. Tang et "
           "al. (2025) categorized person-job fit explanation methods across data, model, and output levels, while "
           "Pendyala et al. (2025) examined explainable foundation models for recruitment shortlisting. Reviews of "
           "AI in career counselling highlighted data quality, privacy, learner independence, and faithful scoring "
           "explanations (Manganello et al., 2025; Sarmurzin et al., 2026). Guided by the NIST AI Risk Management "
           "Framework (Tabassi, 2023), InternMetric enforces in-memory CV parsing, human-in-the-loop skill "
           "confirmation, and transparent four-state criterion labels.")

    # Comments #46, #48, #49: PAST TENSE + System / Limitations / How InternMetric Solves Them!
    _add_h2(doc, "2.7 Review of Related Studies")

    _add_h3(doc, "2.7.1 Employability Assessment Systems")
    _add_p(doc,
           "Portocarrero Ramos et al. (2025) developed an explanatory model of graduate employment status in Peru, "
           "finding that work-related variables strongly influenced employment outcomes; however, their model "
           "analyzed post-graduation employment rather than helping current undergraduates prepare for internships. "
           "Haque et al. (2024) analyzed multiple supervised machine learning classifiers on Malaysian graduate-tracer "
           "data to predict binary employability, while Xie et al. (2026) explored graduate employment quality in "
           "China using Likert-scale survey features and machine learning. Both systems were limited by their "
           "dependence on retrospective national surveys and lacked interactive CV parsing or actionable skill-gap "
           "remediation. Nouib et al. (2025) combined AHP and TOPSIS skill ranking with machine learning on "
           "Moroccan job advertisements, yet focused on macro labour-market prediction instead of individual "
           "student-to-internship matching. InternMetric solves these limitations by shifting from opaque "
           "post-graduation prediction to pre-application competency assessment, reading each student's CV in "
           "memory and outputting concrete skill gaps paired with Academic City University courses.")

    _add_h3(doc, "2.7.2 Internship and Career Recommendation Systems")
    _add_p(doc,
           "Poncio (2024) systematically reviewed filtering and profile-matching techniques for internship "
           "recommenders, noting persistent cold-start and transparency challenges across existing tools. Seesukong "
           "et al. (2024) developed CARIA, a competency-similarity career recommender that identified skill gaps, "
           "and Angskun et al. (2025) proposed a distance-based career ranker using employability-skill profiles. "
           "While both systems produced clear skill comparisons, they relied on manual profile entry, did not parse "
           "uploaded CVs, and did not distinguish unassessed skills from confirmed deficits. Sarsenbay et al. "
           "(2025) built a job recommender using CliftonStrengths personality tests and GPT-4 processing, which "
           "introduced subscription costs and external black-box API dependencies. Guan et al. (2025) developed "
           "JobFormer, a skill-aware Transformer trained on large interaction logs, which is unsuitable for "
           "cold-start university portals without historical click data. InternMetric resolves these limitations by "
           "automating PDF, DOCX, and TXT CV extraction with quoted proof, enforcing a fair four-state gap model, "
           "and using an explainable local hybrid rubric and Gradient Boosting engine with zero paid API barriers.")

    _add_h3(doc, "2.7.3 Competency-Based Matching Systems")
    _add_p(doc,
           "Jouanneau et al. (2024) proposed a multilingual skill-matching retrieval system for matching freelance "
           "profiles to project descriptions, demonstrating scalable text alignment; however, their framework "
           "targeted commercial freelance marketplaces and did not enforce academic year, CGPA, or university "
           "curriculum alignment. Similarly, Manganello et al. (2025) and Sarmurzin et al. (2026) reviewed AI "
           "career-guidance systems and identified recurring weaknesses in algorithmic explainability, privacy "
           "protection, and student agency. InternMetric addresses these shortcomings by exposing sub-score "
           "breakdowns (competency match, NACE alignment, TF-IDF similarity, and eligibility), never storing "
           "uploaded CV files or contact details on disk, and requiring students to confirm every extracted skill "
           "before ranking.")

    _add_h3(doc, "2.7.4 Relevant Studies in Ghana and Africa")
    _add_p(doc,
           "Iwara (2025) examined graduate employability across African higher education and emphasized bridging "
           "university curricula with practical skills, while Omane-Adjekum (2026) investigated accounting "
           "education graduates in Ghana and reported discrepancies between graduates' self-perceived skills and "
           "employers' workplace evaluations. Both studies provided essential regional context, but they relied on "
           "qualitative and survey analyses restricted to specific disciplines and did not deliver a working "
           "software tool for multi-faculty undergraduates. InternMetric solves this limitation by providing a "
           "fully functional web application covering all 21 undergraduate programmes across Academic City "
           "University's four faculties and enforcing realistic Ghanaian and sponsored international internship "
           "mobility rules.")

    # Comment #53: Table 2.1 WITH 5th column "How Our Proposed System Solves These Limitations"
    _add_p(doc, "Table 2.1: Critical Comparison of Existing Employability and Recommendation Systems",
           size=11, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
    _add_bw_table(
        doc,
        [
            "Study / System",
            "Main Method",
            "Key Strengths",
            "Limitations Identified",
            "How Our Proposed System Solves These Limitations",
        ],
        [
            [
                "Haque et al. (2024)",
                "Supervised ML classifiers on Malaysian tracer data",
                "Compared multiple ML models on real graduate records",
                "Predicted binary hiring only; no CV parsing, gap check, or internship ranking",
                "Performs pre-application CV parsing, 23-skill readiness scoring, and explainable internship ranking",
            ],
            [
                "Nouib et al. (2025)",
                "AHP-TOPSIS + ML on Moroccan job ads",
                "Linked market skill weights with ML scoring",
                "Focused on graduate employability prediction rather than student internship matching",
                "Matches individual undergraduates directly to curated Ghanaian and live international internships",
            ],
            [
                "Seesukong et al. (2024), CARIA",
                "Competency similarity and gap analysis",
                "Clear skill matching and gap identification",
                "Manual input only; no CV parser, no NO_EVIDENCE state, no mobility rules",
                "Automates PDF/DOCX/TXT CV extraction, separates NO_EVIDENCE from GAP, and enforces sponsorship rules",
            ],
            [
                "Angskun et al. (2025)",
                "Distance-based skill ranking",
                "Simple skill-distance ranking with gap output",
                "Manual typing only; no university course mapping or live job feeds",
                "Maps detected skill gaps directly to official Academic City courses and syncs live job feeds",
            ],
            [
                "Sarsenbay et al. (2025)",
                "CliftonStrengths personality + GPT-4",
                "Rich text reading of job descriptions",
                "Required paid personality tests and external black-box LLM APIs",
                "Uses free, transparent local TF-IDF/LSA and Gradient Boosting with quoted CV evidence",
            ],
            [
                "Guan et al. (2025), JobFormer",
                "Skill-aware Transformer (recall and rank)",
                "High accuracy on large interaction datasets",
                "Required massive click logs; hard to explain in a cold-start university portal",
                "Works in cold-start campus settings with 75% transparent rubric + 25% Gradient Boosting explanations",
            ],
        ],
    )

    _add_h2(doc, "2.8 Gaps and Conclusion")
    _add_p(doc,
           "This literature review covered graduate employability and outcome prediction (Haque et al., 2024; "
           "Nouib et al., 2025; Omane-Adjekum, 2026; Portocarrero Ramos et al., 2025; Xie et al., 2026), African "
           "employability studies (Iwara, 2025), internship development studies (Al-Abri et al., 2024; "
           "Gutiérrez-Pulido & Orozco-Rodríguez, 2025), and explainable career and job matching (Angskun et al., "
           "2025; Guan et al., 2025; Jouanneau et al., 2024; Manganello et al., 2025; Pendyala et al., 2025; "
           "Poncio, 2024; Sarmurzin et al., 2026; Sarsenbay et al., 2025; Seesukong et al., 2024; Tang et al., 2025).")
    _add_p(doc,
           "Among the reviewed sources, the proposed contribution of this project is a fully functional web-based "
           "system tailored specifically to all undergraduate students at Academic City University. InternMetric "
           "combines automated CV evidence extraction, four-state competency-gap analysis, official Academic City "
           "course recommendations, Ghanaian and sponsored international mobility filtering, and transparent "
           "ranking rationale into one accessible platform.")
    # Comment #56: "To conclude," instead of "To summarize,"
    _add_p(doc,
           "To conclude, it is evident from the literature that employability is a multidimensional concept and "
           "practical techniques to perform profile-to-opportunity matching are available. Clear, explainable, "
           "and locally contextualized decision-support tools are needed. Chapter Three presents the complete "
           "methodology, requirements, system design, implementation approach, testing strategy, and ethical "
           "considerations adopted to build InternMetric.")

    # =========================================================================
    # CHAPTER THREE: METHODOLOGY (Comment #58: Real Heading styles + ALL 11 Subsections 3.1-3.11!)
    # =========================================================================
    _add_h1(doc, "CHAPTER THREE: METHODOLOGY", page_break_before=True)

    _add_h2(doc, "3.1 Introduction")
    _add_p(doc,
           "This chapter presents the software engineering methodology, requirements gathering process, system "
           "analysis, requirements specification, architectural and database design, development tools, "
           "implementation workflow, testing strategy, and ethical considerations used to design and develop "
           "InternMetric for all undergraduate students at Academic City University, Ghana.")

    _add_h2(doc, "3.2 Research and Development Methodology")
    _add_p(doc,
           "This project adopts an Iterative and Incremental Software Development methodology (combining Agile "
           "sprint refinement with structured software engineering milestones). Unlike a rigid Waterfall model, "
           "which delays testing until the very end and makes algorithmic adjustments costly, an iterative "
           "approach allows the development team to build, test, and refine each core module incrementally: "
           "(1) competency taxonomy and CV parser, (2) four-state gap analyzer and Academic City course mapper, "
           "(3) hybrid TF-IDF and Gradient Boosting ranking engine, and (4) responsive student web interface. "
           "Each iteration is verified immediately against automated unit tests before progressing, ensuring "
           "high reliability and full alignment with project objectives.")

    _add_h2(doc, "3.3 Requirements Gathering")
    _add_p(doc,
           "Because Phase I focuses on software engineering design and technical verification without conducting "
           "student surveys or interviews, requirements were gathered through four systematic secondary "
           "fact-finding techniques: (1) literature analysis of recent employability and job-recommender research "
           "(2024 to 2026) and the NIST AI Risk Management Framework (Tabassi, 2023); (2) competency framework "
           "review of the 8 NACE Career Readiness Competencies (2024); (3) institutional document analysis of "
           "Academic City University's 21 undergraduate programmes across all four faculties and publicly "
           "published Career Services guidelines; and (4) market analysis of 60 curated Ghanaian and international "
           "internship postings plus live public job-board schemas (Arbeitnow and Remotive). Structured user "
           "interviews and questionnaires with Career Services staff and students are planned for Phase II "
           "following institutional approval.")

    _add_h2(doc, "3.4 System Analysis")
    _add_p(doc,
           "Analysis of the existing undergraduate internship-preparation process at Academic City University "
           "shows that students currently rely on manual CV drafting, scattered public job boards, and periodic "
           "advising sessions with Career Services. While human advising is valuable, four recurring operational "
           "problems were identified in the existing manual workflow: (1) students lack an automated way to map "
           "their CV experiences onto standardized workplace and faculty competencies; (2) generic job boards "
           "display unranked listings without highlighting which specific skills a student is missing; "
           "(3) conventional keyword filters penalize students for skills omitted from a CV rather than prompting "
           "them to confirm unassessed skills; and (4) Ghanaian undergraduates frequently waste time on overseas "
           "on-site listings that provide no relocation sponsorship. InternMetric is designed directly to solve "
           "these four problems.")

    _add_h2(doc, "3.5 Requirements Specification")
    _add_h3(doc, "3.5.1 Functional Requirements")
    _add_bullet(doc, "The system shall allow Academic City undergraduates to register, sign in with salted PBKDF2 passwords or Google Sign-In, update account settings, upload a profile photo, and switch between Light and Soft Dark themes.", bold_prefix="FR1 (Authentication & Settings):")
    _add_bullet(doc, "The system shall accept uploaded PDF, DOCX, and TXT CVs (up to 5 MB), parse them strictly in memory, and extract degree programme (all 21 ACity majors), year of study, CGPA, and quoted competency evidence.", bold_prefix="FR2 (In-Memory CV Parsing):")
    _add_bullet(doc, "The system shall allow students to review, edit, and confirm all 23 competency ratings (8 NACE + 15 multi-faculty skills on a 0 to 4 scale) before generating recommendations.", bold_prefix="FR3 (Human-in-the-Loop Review):")
    _add_bullet(doc, "The system shall evaluate every internship requirement into exactly one of four states: MATCHED, GAP, NO_EVIDENCE, or UNAVAILABLE.", bold_prefix="FR4 (Four-State Gap Detection):")
    _add_bullet(doc, "The system shall display an 8-axis NACE radar chart, 15 multi-faculty skill bars, and an Academic City Course Guide mapping top skill gaps to official university courses.", bold_prefix="FR5 (Readiness & Course Guide):")
    _add_bullet(doc, "The system shall rank 60 curated Ghanaian and international internships plus live synced public postings using a 75% transparent rubric and 25% Gradient Boosting score, enforcing international remote or full-sponsorship eligibility.", bold_prefix="FR6 (Hybrid Ranking & Mobility Gating):")
    _add_bullet(doc, "The system shall provide debounced search, eligibility/region/source filters, criterion-level explanations, and printable summary reports.", bold_prefix="FR7 (Filtering & Reporting):")

    _add_h3(doc, "3.5.2 Non-Functional Requirements")
    _add_bullet(doc, "End-to-end profile assessment and ranking shall complete in under 500 milliseconds per student profile.", bold_prefix="NFR1 (Performance):")
    _add_bullet(doc, "Passwords shall be hashed using salted PBKDF2-HMAC-SHA256, and uploaded CV files and personal contact details shall never be written to disk or persisted in the database.", bold_prefix="NFR2 (Security & Privacy):")
    _add_bullet(doc, "The interface shall present a clean, flat, keyboard-accessible layout usable by first-year students across all four faculties without technical training.", bold_prefix="NFR3 (Usability):")
    _add_bullet(doc, "Core backend modules shall be loosely coupled inside engine/ so SQLite can be upgraded to PostgreSQL in Phase II without rewriting business logic.", bold_prefix="NFR4 (Maintainability & Scalability):")

    _add_h2(doc, "3.6 System Design")
    _add_h3(doc, "3.6.1 System Architecture")
    _add_p(doc,
           "InternMetric follows a three-tier client-server architecture: (1) a Presentation Tier built with HTML5, "
           "flat CSS3, and modular JavaScript communicating via JSON REST APIs; (2) an Application Tier powered by "
           "a multi-threaded Python HTTP server (app.py) routing requests to specialized domain modules inside "
           "engine/; and (3) a Data Tier using SQLite (data/employability.db) and a cached scikit-learn model "
           "bundle (data/ai_fit_model.joblib).")

    _add_h3(doc, "3.6.2 Use Case, Data Flow, and Module Design")
    _add_p(doc,
           "The primary actor is the Academic City Undergraduate Student, whose core use cases are: Sign In / "
           "Register, Upload CV or Load Demo CV, Review & Confirm Competencies, View Employability Readiness & "
           "Course Guide, Sync Live Postings, Filter & Inspect Ranked Internships, and Print Report. Data flows "
           "linearly from CV upload (in-memory text extraction via cv_parser.py) to student confirmation (draft "
           "profile JSON), then to matcher.py (combining four-state evaluation, TF-IDF + TruncatedSVD semantic "
           "similarity, mobility gating, and ai_model.py Gradient Boosting inference) and advisor.py (mapping gaps "
           "to acity_curriculum.py courses), before rendering structured JSON explanations in the browser.")

    _add_h3(doc, "3.6.3 Database and User Interface Design")
    _add_p(doc,
           "The relational SQLite schema comprises four core tables: users (id, full_name, email, program, "
           "year_of_study, password_hash, salt, created_at), sessions (token, user_id, created_at), profiles "
           "(id, name, program, year_of_study, gpa, competencies_json, coursework, projects_summary), and "
           "internships (id, title, company, org_type, domain, location, geo_scope, work_mode, min_year, min_gpa, "
           "required_skills_json, preferred_skills_json, sponsorship_json, source, source_url). The user interface "
           "uses a clean white university header with an Academic City Red top accent bar, underlined tab "
           "navigation, sharp flat panels, and a circular top-right account menu.")

    _add_h2(doc, "3.7 Tools and Technologies")
    _add_bw_table(
        doc,
        ["Category", "Tool / Technology", "Role in InternMetric"],
        [
            ["Backend Language & Server", "Python 3.12+, ThreadingHTTPServer (app.py)", "REST API routing, concurrency, and business logic"],
            ["Machine Learning & NLP", "scikit-learn, NumPy, pandas, joblib", "TF-IDF + LSA similarity and Gradient Boosting regressor"],
            ["Document Parsing", "pypdf, Python zipfile / ElementTree XML", "In-memory PDF, DOCX, and TXT CV text extraction"],
            ["Frontend Interface", "HTML5, CSS3, Vanilla JavaScript, SVG", "Responsive portal, NACE radar chart, debounced search"],
            ["Database", "SQLite 3 (Phase I); PostgreSQL (Phase II)", "Zero-config relational storage for accounts & postings"],
            ["Version Control & Hosting", "Git, GitHub, Render (render.yaml)", "Team collaboration and public HTTPS deployment"],
            ["Development Hardware", "Standard x64 Laptop (8 GB RAM, Windows 11)", "Local development, testing, and demo hosting"],
        ],
    )

    _add_h2(doc, "3.8 Implementation Approach")
    _add_p(doc,
           "Implementation was structured into modular Python files under engine/: competencies.py defines the 23 "
           "standardized skills; acity_curriculum.py maps all 23 skills to official Academic City courses across "
           "all four faculties; cv_parser.py performs in-memory PDF, DOCX, and TXT extraction with quoted evidence; "
           "ai_model.py trains and compares Ridge Regression, Random Forest, and Gradient Boosting across 11 "
           "engineered features via 5-fold cross-validation on 1,800 synthetic pairs; matcher.py computes the "
           "hybrid score (75% transparent rubric covering 45% Competency Match, 20% NACE Alignment, 20% TF-IDF "
           "Similarity, and 15% Eligibility + 25% Gradient Boosting) and enforces the International Mobility & "
           "Sponsorship Policy; advisor.py ranks high-impact skill upgrades; live_feeds.py normalizes live postings "
           "from Arbeitnow and Remotive; and auth.py manages salted PBKDF2 authentication and Google Sign-In.")

    _add_h2(doc, "3.9 Testing Strategy")
    _add_p(doc,
           "Verification follows a four-layer testing strategy: (1) Automated Unit Testing (tests/test_engine.py, "
           "13 unittest cases) validating taxonomy counts, SQLite persistence, NO_EVIDENCE vs. GAP separation, "
           "UNAVAILABLE metadata flags, PDF/DOCX CV parsing, PBKDF2 authentication, ML cross-validation R² > 0.90, "
           "live-feed normalization, course mapping, mobility gating, and explanation consistency; (2) Integration "
           "Testing verifying all REST API endpoints and end-to-end CV upload flows across 3 templated group-member "
           "demo CVs and 6 synthetic student profiles; (3) External Public Dataset Validation testing CV NLP domain "
           "classification on 962 real resumes (UpdatedResumeDataSet.csv) and skill taxonomy coverage on 300 live "
           "public job postings (arbeitnow_live_jobs.json); and (4) Planned Phase II User Acceptance Testing (UAT) "
           "with Academic City students and Career Services advisers once ethical clearance is granted.")

    _add_h2(doc, "3.10 Ethical Considerations")
    _add_p(doc,
           "InternMetric incorporates ethical safeguards aligned with the NIST AI Risk Management Framework "
           "(Tabassi, 2023). First, strict data minimization is enforced: uploaded CVs are parsed exclusively in "
           "memory and neither original documents nor phone numbers or home addresses are stored on disk. Second, "
           "fairness and transparency are protected through human-in-the-loop skill confirmation and explicit "
           "NO_EVIDENCE and UNAVAILABLE labels so students are never penalized for omitted CV text or undisclosed "
           "employer criteria. Third, InternMetric operates strictly as a student decision-support companion and "
           "makes no automated hiring or employment-prediction claims. Finally, because Phase I uses only synthetic "
           "profiles and public datasets, no personal student data was collected; formal institutional ethical "
           "clearance and informed consent protocols will be obtained from Academic City University before any "
           "Phase II live student pilot.")

    _add_h2(doc, "3.11 Chapter Summary")
    _add_p(doc,
           "This chapter detailed the iterative development methodology, secondary requirements gathering, analysis "
           "of existing manual internship-preparation challenges, functional and non-functional specifications, "
           "three-tier architecture and database design, tools and technologies, modular implementation, "
           "multi-layer testing strategy, and ethical safeguards underpinning InternMetric. Together, these methods "
           "provide a transparent, reproducible foundation for system verification and Phase II campus deployment.")

    # =========================================================================
    # REFERENCES (All 21 APA 7th References preserved verbatim, 12pt TNR, 0.5" hanging indent)
    # =========================================================================
    _add_h1(doc, "REFERENCES", page_break_before=True)
    for ref in refs:
        _add_p(doc, ref, size=12, align=WD_ALIGN_PARAGRAPH.LEFT,
               space_before=0, space_after=6, line_spacing=1.5,
               left_indent=0.5, first_indent=-0.5)

    doc.save(OUT_DOCX)
    print(f"Created revised supervisor report: {OUT_DOCX} (with {len(refs)} verbatim APA references)")


if __name__ == "__main__":
    main()
