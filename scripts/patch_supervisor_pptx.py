r"""
Applies all 9 of Miss Ellen A. Abanga's comments from her reviewed PowerPoint
(`media_1796601480061_60c259a0.pptx`) directly into `docs/InternMetric_Phase1_Defense.pptx`.

Comments addressed:
  1. Slide 1 (Title): Keep AI focus consistent with Chapter 3 methodology; fix
     text-box height (0.83" -> 3.05") so title & names are clearly readable.
  2. Slide 2 (Outline): Revise outline after removing INNOVATION.
  3. Slides 3 & 4 (Background, Problem Statement): Keep content intact; unify body
     font to consistent 17pt Times New Roman.
  4. Slide 5 (Literature Review): Convert bullets into a 5-column table with exact
     columns: Author(s) | Year | Title of Paper | What They Did | Limitations.
  5. Slide 6 (Objectives): Use numbered objectives (1, 2, 3, 4) instead of bullets;
     consistent 17pt Times New Roman.
  6. Slide 7 (Methodology): Revise to reflect the updated Chapter Three (3.1-3.11)
     including explicit AI integration (TF-IDF/LSA + Gradient Boosting), 3-tier
     architecture, testing strategy, and ethical considerations; consistent 17pt TNR.
  7. Slide 8 (Significance of the Study): Standardize font size to 17pt TNR (matching
     other slides) and lead with the primary project goal as Significance #1.
  8. Slide 9 (Innovation): Removed per supervisor instruction.
  9. Slides 12 & 13 (Turnitin Similarity & AI Reports): Removed per supervisor instruction.
  10. Strip all PowerPoint review comment XML files cleanly.
"""

import os
import zipfile
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_PPTX = r"C:/Users/DELL/.gemini/antigravity/brain/b111e2f0-c16d-44c5-b2bc-6d295c97e22c/.user_uploaded/media_1796601480061_60c259a0.pptx"
OUT_PPTX = os.path.join(ROOT, "docs", "InternMetric_Phase1_Defense.pptx")

FONT = "Times New Roman"
BLACK = RGBColor(0x00, 0x00, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACITY_RED = RGBColor(0xA6, 0x19, 0x2E)
ROW_ALT = RGBColor(0xF7, 0xF7, 0xF7)
BORDER_HEX = "BFBFBF"


def _set_run(run, text=None, size_pt=17, bold=False, color=BLACK):
    if text is not None:
        run.text = text
    run.font.name = FONT
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color


def _set_no_bullet(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    for tag in ("a:buChar", "a:buAutoNum", "a:buBlip", "a:buNone"):
        el = pPr.find(qn(tag))
        if el is not None:
            pPr.remove(el)
    buNone = etree.SubElement(pPr, qn("a:buNone"))
    pPr.set("marL", "0")
    pPr.set("indent", "0")


def _set_cell_borders(cell, color_hex=BORDER_HEX, width_emu="6350"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(qn(f"a:{edge}"))
        if old is not None:
            tcPr.remove(old)
        ln = etree.SubElement(tcPr, qn(f"a:{edge}"))
        ln.set("w", width_emu)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solidFill = etree.SubElement(ln, qn("a:solidFill"))
        srgbClr = etree.SubElement(solidFill, qn("a:srgbClr"))
        srgbClr.set("val", color_hex)


def _delete_slide(prs, slide_index_0based):
    xml_slides = prs.slides._sldIdLst
    sldId = xml_slides[slide_index_0based]
    rId = sldId.rId
    prs.part.drop_rel(rId)
    xml_slides.remove(sldId)


def _strip_comments_from_pptx(path):
    """Remove PowerPoint modern/legacy comment XML parts and their rels."""
    tmp = path + ".tmp"
    with zipfile.ZipFile(path, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            name = item.filename
            if "ppt/comments/" in name or "commentAuthors" in name:
                continue
            data = zin.read(name)
            if name == "[Content_Types].xml":
                root = etree.fromstring(data)
                for ov in list(root):
                    part = ov.get("PartName", "")
                    if "comment" in part.lower():
                        root.remove(ov)
                data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
            elif name.endswith(".rels"):
                root = etree.fromstring(data)
                for rel in list(root):
                    tgt = rel.get("Target", "")
                    typ = rel.get("Type", "")
                    if "comment" in tgt.lower() or "comment" in typ.lower():
                        root.remove(rel)
                data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
            zout.writestr(item, data)
    os.replace(tmp, path)


def main():
    prs = Presentation(SRC_PPTX)

    # ------------------------------------------------------------------
    # Slide 1 (index 0): Fix cramped height so title & authors are legible
    # ------------------------------------------------------------------
    s1 = prs.slides[0]
    sh0 = s1.shapes[0]
    sh0.left = Inches(0.85)
    sh0.top = Inches(2.15)
    sh0.width = Inches(8.30)
    sh0.height = Inches(3.05)
    tf = sh0.text_frame
    tf.word_wrap = True
    # Remove auto-shrink if present
    bodyPr = tf._txBody.find(qn("a:bodyPr"))
    if bodyPr is not None:
        for tag in ("a:normAutofit", "a:spAutofit"):
            el = bodyPr.find(qn(tag))
            if el is not None:
                bodyPr.remove(el)
    for idx, p in enumerate(tf.paragraphs):
        p.alignment = PP_ALIGN.CENTER
        txt = p.text.strip()
        if idx == 0:
            p.space_after = Pt(6)
            for r in p.runs:
                _set_run(r, size_pt=22, bold=True, color=WHITE)
        elif txt.startswith("Chapters"):
            p.space_after = Pt(14)
            for r in p.runs:
                _set_run(r, size_pt=14, bold=False, color=WHITE)
        elif txt.startswith("Supervisor"):
            p.space_before = Pt(10)
            p.space_after = Pt(4)
            for r in p.runs:
                _set_run(r, size_pt=14, bold=True, color=WHITE)
        elif txt.startswith("Faculty"):
            for r in p.runs:
                _set_run(r, size_pt=13, bold=False, color=WHITE)
        else:
            p.space_after = Pt(2)
            for r in p.runs:
                _set_run(r, size_pt=14, bold=(txt == "By"), color=WHITE)

    # ------------------------------------------------------------------
    # Slide 2 (index 1): Revise Outline (remove INNOVATION)
    # ------------------------------------------------------------------
    s2 = prs.slides[1]
    tf2 = s2.shapes[1].text_frame
    outline_items = [
        "BACKGROUND",
        "PROBLEM STATEMENT",
        "LITERATURE REVIEW",
        "OBJECTIVES",
        "METHODOLOGY",
        "SIGNIFICANCE OF THE STUDY",
        "REFERENCES",
    ]
    tf2.clear()
    for i, item in enumerate(outline_items):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.space_after = Pt(10)
        r = p.add_run()
        _set_run(r, text=item, size_pt=19, bold=False, color=BLACK)

    # ------------------------------------------------------------------
    # Slides 3 & 4 (indices 2, 3): Keep text intact; unify font to 17pt TNR
    # ------------------------------------------------------------------
    for s_idx in (2, 3):
        tf_body = prs.slides[s_idx].shapes[1].text_frame
        for p in tf_body.paragraphs:
            p.space_after = Pt(10)
            for r in p.runs:
                _set_run(r, size_pt=17, bold=bool(r.font.bold), color=BLACK)

    # ------------------------------------------------------------------
    # Slide 5 (index 4): LITERATURE REVIEW -> 5-column table per comment
    # Columns: Author(s) | Year | Title of Paper | What They Did | Limitations
    # ------------------------------------------------------------------
    s5 = prs.slides[4]
    # Remove old bullet text shape (Shape 1)
    old_sh = s5.shapes[1]
    old_sh._element.getparent().remove(old_sh._element)

    rows_data = [
        ["Author(s)", "Year", "Title of Paper", "What They Did", "Limitations"],
        [
            "Seesukong et al.",
            "2024",
            "CARIA: A Personalized Career Recommender Based on Individual Competency Similarity Measure",
            "Recommended careers by measuring competency similarity and detecting skill gaps",
            "Manual profile entry only; no automated CV parsing or unassessed-skill handling",
        ],
        [
            "Haque et al.",
            "2024",
            "Graduate Employability Prediction Using Machine Learning Classifiers",
            "Compared ML classifiers to predict graduate employment outcomes from surveys",
            "Retrospective survey prediction only; no pre-application gap analysis or internship matching",
        ],
        [
            "Angskun et al.",
            "2025",
            "Improving Employment Opportunities by Recommending Student Careers Based on Employability Skills",
            "Ranked student career options using distance-based employability skill scoring",
            "Relied on manual inputs; no CV extraction, university course mapping, or live feeds",
        ],
        [
            "Guan et al.",
            "2025",
            "JobFormer: Skill-Aware Job Recommendation with Semantic-Enhanced Transformer",
            "Built a skill-aware Transformer trained on large historical job interaction logs",
            "Cold-start barrier on campus; black-box scoring lacks transparent student explanations",
        ],
        [
            "Manganello et al.",
            "2025",
            "Machine Learning for Post-Diploma Educational and Career Guidance",
            "Reviewed AI career-guidance systems and highlighted explainability and privacy needs",
            "Literature review only; did not implement a working multi-faculty student web portal",
        ],
        [
            "Omane-Adjekum",
            "2026",
            "Employability and Work Performance of Accounting Education Graduates in Ghana",
            "Investigated differences between graduate self-rated skills and employer expectations in Ghana",
            "Single-discipline survey study; no automated CV assessment or internship recommender",
        ],
    ]

    tbl_shape = s5.shapes.add_table(
        len(rows_data), 5, Inches(0.45), Inches(1.02), Inches(9.10), Inches(3.85)
    )
    tbl = tbl_shape.table
    col_widths = [Inches(1.25), Inches(0.55), Inches(2.50), Inches(2.40), Inches(2.40)]
    for c_i, w in enumerate(col_widths):
        tbl.columns[c_i].width = w

    for r_i, row_vals in enumerate(rows_data):
        for c_i, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.fill.solid()
            if r_i == 0:
                cell.fill.fore_color.rgb = ACITY_RED
            elif r_i % 2 == 0:
                cell.fill.fore_color.rgb = ROW_ALT
            else:
                cell.fill.fore_color.rgb = WHITE
            _set_cell_borders(cell)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (r_i == 0 or c_i == 1) else PP_ALIGN.LEFT
            r = p.add_run()
            _set_run(
                r,
                text=val,
                size_pt=10 if r_i == 0 else 9.0,
                bold=(r_i == 0 or c_i == 0),
                color=WHITE if r_i == 0 else BLACK,
            )

    # ------------------------------------------------------------------
    # Slide 6 (index 5): OBJECTIVES -> Numbered (1, 2, 3, 4), NOT bulleted; 17pt TNR
    # ------------------------------------------------------------------
    s6 = prs.slides[5]
    tf6 = s6.shapes[1].text_frame
    tf6.clear()
    obj_lines = [
        ("Aim: ", "To design, build, and verify InternMetric, an AI-based web portal that assesses undergraduate employability skills, detects competency gaps, and recommends suitable internships with clear justifications."),
        ("1. ", "To model 23 employability competencies (8 universal NACE + 15 multi-faculty skills) and parse PDF, DOCX, and TXT CVs in memory with quoted evidence."),
        ("2. ", "To implement a fair four-state competency gap checker (Matched, Confirmed Gap, No Evidence, Not Stated) mapped to official Academic City University courses."),
        ("3. ", "To rank curated Ghanaian and live international internships using a hybrid AI engine (75% transparent rubric + 25% Gradient Boosting) with mobility and sponsorship filtering."),
        ("4. ", "To verify system accuracy, fairness, and reliability through automated unit tests, 5-fold cross-validation (R² > 0.90), and public resume and job-posting benchmarks."),
    ]
    for i, (prefix, body) in enumerate(obj_lines):
        p = tf6.paragraphs[0] if i == 0 else tf6.add_paragraph()
        _set_no_bullet(p)
        p.space_after = Pt(10)
        r1 = p.add_run()
        _set_run(r1, text=prefix, size_pt=17, bold=True, color=BLACK)
        r2 = p.add_run()
        _set_run(r2, text=body, size_pt=17, bold=False, color=BLACK)

    # ------------------------------------------------------------------
    # Slide 7 (index 6): METHODOLOGY -> Aligned with updated Chapter 3 & AI focus; 17pt TNR
    # ------------------------------------------------------------------
    s7 = prs.slides[6]
    tf7 = s7.shapes[1].text_frame
    tf7.clear()
    meth_items = [
        ("Development & Requirements: ", "Iterative and Incremental SDLC across 4 cycles; secondary requirements gathered from NACE (2024), all 21 Academic City curricula across 4 faculties, 60 curated roles, and live job boards."),
        ("Three-Tier System Architecture: ", "Presentation Tier (HTML5, CSS3, JavaScript), Application Tier (Python REST server app.py + modular engine/), and Data Tier (SQLite 3 database + cached joblib ML model)."),
        ("AI & Explainable Matching Engine: ", "In-memory CV parsing with quoted proof; TF-IDF + TruncatedSVD semantic similarity; 75% transparent rubric + 25% scikit-learn Gradient Boosting (5-fold CV R² > 0.90) with four-state gap fairness."),
        ("Testing & Ethical Safeguards: ", "13 automated unit tests, 6 synthetic profiles, 3 demo CVs, 962 public resumes, and 300 live postings; NIST AI RMF privacy (no CV or contact storage on disk; Phase II UAT after ethical clearance)."),
    ]
    for i, (lead, body) in enumerate(meth_items):
        p = tf7.paragraphs[0] if i == 0 else tf7.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run()
        _set_run(r1, text=lead, size_pt=17, bold=True, color=BLACK)
        r2 = p.add_run()
        _set_run(r2, text=body, size_pt=17, bold=False, color=BLACK)

    # ------------------------------------------------------------------
    # Slide 8 (index 7): SIGNIFICANCE OF THE STUDY -> 17pt TNR + Project Goal as #1
    # ------------------------------------------------------------------
    s8 = prs.slides[7]
    tf8 = s8.shapes[1].text_frame
    tf8.clear()
    sig_items = [
        ("Closing the Pre-Application Skill Gap (Primary Goal): ", "Empowers Academic City undergraduates across all 4 faculties (21 programmes) to assess their CV against employer expectations before applying and close skill gaps early."),
        ("Direct University Curriculum Alignment: ", "Links every student's confirmed competency gaps to official Academic City University courses, connecting classroom study to practical workplace readiness."),
        ("Fair & Transparent Internship Discovery: ", "Replaces black-box job boards with explainable scores, never penalizes unmentioned CV skills, and filters realistic Ghanaian and sponsored international internships."),
        ("Supporting Career Services & Students: ", "Complements Academic City Career Services with clear NACE radar charts, quoted CV evidence, and printable reports accessible from any browser."),
    ]
    for i, (lead, body) in enumerate(sig_items):
        p = tf8.paragraphs[0] if i == 0 else tf8.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run()
        _set_run(r1, text=lead, size_pt=17, bold=True, color=BLACK)
        r2 = p.add_run()
        _set_run(r2, text=body, size_pt=17, bold=False, color=BLACK)

    # ------------------------------------------------------------------
    # Delete Slides 13 (idx 12), 12 (idx 11), and 9 (idx 8) in reverse order
    # ------------------------------------------------------------------
    for del_idx in (12, 11, 8):
        _delete_slide(prs, del_idx)

    prs.save(OUT_PPTX)
    _strip_comments_from_pptx(OUT_PPTX)
    print(f"Saved updated presentation ({len(prs.slides)} slides): {OUT_PPTX}")


if __name__ == "__main__":
    main()
