r"""
Surgically formats the automatic Table of Contents in
`docs/InternMetric_Chapters_1_to_3_Final.docx` to match the exact visual
structure and hierarchy of the Academic City University template thesis
(`10201100073_CS1_KENNETH_TETTEH__(1).docx`), WITHOUT copying any content from
the template and WITHOUT altering any body text, headings wording, or Table 2.1.

Fixes:
  1. Removes Cover/Title page title paragraphs from TOC by switching them from
     Heading 1 to Normal while preserving their exact 14pt Bold TNR Centered look.
  2. Moves Chapter Two's `2.1 Introduction` from Heading 1 to Heading 2 (12pt
     Bold TNR Left) so it nests cleanly at TOC Level 2.
  3. Strips stray Word `<w:numPr>` auto-numbering from `2.7 Review of Related
     Studies` and `2.8 Gaps and Conclusion` so double numbers (`2.2 2.7`, `2.3 2.8`)
     disappear.
  4. Styles `toc 1`, `toc 2`, `toc 3` to match the template:
       - toc 1: Times New Roman 11pt Bold, flush left, space_before=10pt, dot leaders
       - toc 2: Times New Roman 10.5pt Bold Italic, indent 0.35", space_before=4pt, dot leaders
       - toc 3: Times New Roman 10pt Bold, indent 0.65", space_before=2pt, dot leaders
"""

import os
import sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "docs", "InternMetric_Chapters_1_to_3_Final.docx")
FONT = "Times New Roman"
BLACK = RGBColor(0x00, 0x00, 0x00)


def _set_run_font(run, size_pt=None, bold=None, italic=None):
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


def _set_style_font_and_tabs(style, size_pt, bold, italic, left_in, sb_pt, sa_pt, right_tab_twips):
    style.font.name = FONT
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = BLACK

    rPr = style._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)

    pf = style.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.left_indent = Inches(left_in)
    pf.first_line_indent = Inches(0)
    pf.space_before = Pt(sb_pt)
    pf.space_after = Pt(sa_pt)
    pf.line_spacing = 1.15

    pPr = style._element.get_or_add_pPr()
    old_tabs = pPr.find(qn("w:tabs"))
    if old_tabs is not None:
        pPr.remove(old_tabs)
    tabs = OxmlElement("w:tabs")
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:leader"), "dot")
    tab.set(qn("w:pos"), str(right_tab_twips))
    tabs.append(tab)
    pPr.append(tabs)


def _remove_numPr(paragraph):
    pPr = paragraph._p.find(qn("w:pPr"))
    if pPr is not None:
        numPr = pPr.find(qn("w:numPr"))
        if numPr is not None:
            pPr.remove(numPr)


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else TARGET
    doc = Document(TARGET)

    # Calculate content width in twips (1 inch = 1440 twips) from TOC section
    sec = doc.sections[-1]
    content_in = (sec.page_width - sec.left_margin - sec.right_margin) / 914400.0
    right_tab_twips = int(round(content_in * 1440))
    print(f"Content width: {content_in:.2f} in ({right_tab_twips} twips)")

    # 1. Fix the 5 heading glitches without touching ANY body text or heading wording
    for i, p in enumerate(doc.paragraphs):
        txt = p.text.strip()
        if i < 45 and txt.upper() == "AI-BASED EMPLOYABILITY ASSESSMENT AND INTERNSHIP RECOMMENDATION SYSTEM":
            p.style = doc.styles["Normal"]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Inches(0)
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True, italic=False)
            print(f"Removed cover/title [{i}] from TOC (kept 14pt bold centered look)")

        elif txt.upper() == "TABLE OF CONTENTS":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(12)
            for r in p.runs:
                _set_run_font(r, size_pt=14, bold=True, italic=False)

        elif i > 120 and txt == "Introduction" and p.style.name == "Heading 1":
            # Chapter Two's 2.1 Introduction -> Heading 2 (12pt bold left)
            p.style = doc.styles["Heading 2"]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True, italic=False)
            print(f"Fixed Chapter 2 [{i}] 'Introduction' -> Heading 2 (TOC level 2)")

        elif txt in ("2.7 Review of Related Studies", "2.8 Gaps and Conclusion"):
            _remove_numPr(p)
            p.style = doc.styles["Heading 2"]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                _set_run_font(r, size_pt=12, bold=True, italic=False)
            print(f"Removed stray auto-numbering from [{i}] {txt!r}")

    # 2. Style Word's built-in toc 1, toc 2, toc 3 to match the Academic City template
    _set_style_font_and_tabs(
        doc.styles["toc 1"],
        size_pt=11.0,
        bold=True,
        italic=False,
        left_in=0.0,
        sb_pt=10.0,
        sa_pt=2.0,
        right_tab_twips=right_tab_twips,
    )
    _set_style_font_and_tabs(
        doc.styles["toc 2"],
        size_pt=10.5,
        bold=True,
        italic=True,
        left_in=0.35,
        sb_pt=4.0,
        sa_pt=1.0,
        right_tab_twips=right_tab_twips,
    )
    _set_style_font_and_tabs(
        doc.styles["toc 3"],
        size_pt=10.0,
        bold=True,
        italic=False,
        left_in=0.65,
        sb_pt=2.0,
        sa_pt=1.0,
        right_tab_twips=right_tab_twips,
    )

    doc.save(out_path)
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
