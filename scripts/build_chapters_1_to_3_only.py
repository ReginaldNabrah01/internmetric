"""
Create clean Chapters 1 to 3 ONLY duplicates of:
  1. docs/InternMetric_Chapters_1_to_3.docx (from FinalYearProject0_Corrected.docx,
     removing Chapters 4 and 5 and updating the Table of Contents)
  2. docs/InternMetric_Chapters_1_to_3_Defense.pptx (official Academic City template,
     Times New Roman, Outline updated for Chapters 1 to 3 only + 2 Turnitin slides)

Leaves existing FinalYearProject0.docx, FinalYearProject0_Corrected.docx, and
InternMetric_Phase1_Defense.pptx completely untouched.
"""

import os
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import RGBColor
from pptx import Presentation
from pptx.util import Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DOCX = os.path.join(ROOT, "docs", "FinalYearProject0_Corrected.docx")
OUT_DOCX = os.path.join(ROOT, "docs", "InternMetric_Chapters_1_to_3.docx")

TEMPLATE_PPTX = r"C:\Users\DELL\.gemini\antigravity\brain\b111e2f0-c16d-44c5-b2bc-6d295c97e22c\.user_uploaded\media_1796232649916_8256af03.pptx"
OUT_PPTX = os.path.join(ROOT, "docs", "InternMetric_Chapters_1_to_3_Defense.pptx")


def _remove_el(el) -> None:
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def build_ch1_to_3_docx() -> None:
    doc = Document(SRC_DOCX)
    body = doc.element.body

    # 1. Remove Chapter 4 and Chapter 5 TOC lines from TABLE OF CONTENTS
    toc_remove_prefixes = (
        "CHAPTER 4:",
        "4.1 ",
        "4.2 ",
        "4.3 ",
        "CHAPTER 5:",
        "5.1 ",
        "5.2 ",
    )
    for p in list(doc.paragraphs):
        txt = p.text.strip()
        if any(txt.startswith(pref) for pref in toc_remove_prefixes):
            _remove_el(p._element)

    # 2. Remove every body child (paragraphs, tables, images) from "CHAPTER 4" up to (not including) "REFERENCES"
    removing = False
    for child in list(body):
        tag = child.tag.split("}")[-1]
        if tag == "p":
            txt = "".join(t.text or "" for t in child.findall(".//" + qn("w:t"))).strip().upper()
            if txt == "CHAPTER 4":
                removing = True
            elif txt == "REFERENCES":
                removing = False
        if removing:
            _remove_el(child)

    # 3. Guarantee Times New Roman and solid black text everywhere
    for p in doc.paragraphs:
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
            rPr = r._r.get_or_add_rPr()
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is None:
                rFonts = OxmlElement("w:rFonts")
                rPr.insert(0, rFonts)
            for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rFonts.set(qn(attr), "Times New Roman")

    doc.save(OUT_DOCX)
    print(f"Created Chapters 1 to 3 Word document: {OUT_DOCX}")


def _clear_all_slides(prs: Presentation) -> None:
    xml_slides = prs.slides._sldIdLst
    for sld_id in list(xml_slides):
        prs.part.drop_rel(sld_id.rId)
        xml_slides.remove(sld_id)


def _add_content_slide(prs: Presentation, title: str, bullets: list[str], font_pt: int = 16) -> object:
    slide = prs.slides.add_slide(prs.slide_layouts[12])
    if slide.shapes.title:
        slide.shapes.title.text = title
    body = None
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == 1:
            body = ph
            break
    if body is None and len(slide.placeholders) > 1:
        body = slide.placeholders[1]
    if body is not None:
        tf = body.text_frame
        tf.clear()
        for idx, line in enumerate(bullets):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.text = line
            p.space_after = Pt(8)
            for run in p.runs:
                run.font.size = Pt(font_pt)
                run.font.name = "Times New Roman"
    return slide


def build_ch1_to_3_pptx() -> None:
    prs = Presentation(TEMPLATE_PPTX)
    _clear_all_slides(prs)

    # SLIDE 1: Official Title Slide
    s1 = prs.slides.add_slide(prs.slide_layouts[11])
    if s1.shapes:
        tf = s1.shapes[0].text_frame
        tf.clear()
        p0 = tf.paragraphs[0]
        p0.text = "INTERNMETRIC: AI-BASED EMPLOYABILITY ASSESSMENT AND INTERNSHIP RECOMMENDATION SYSTEM"
        for r in p0.runs:
            r.font.bold = True
            r.font.size = Pt(23)
            r.font.name = "Times New Roman"

        for line, sz, bold in [
            ("Chapters 1 to 3 Presentation (All Undergraduate Programmes, Academic City University)", 14, False),
            ("", 8, False),
            ("By", 15, True),
            ("Kwame Agyeman Amankwah (10022300171)", 14, False),
            ("Richard Fiifi Homiah (10022300081)", 14, False),
            ("Reginald Justin Tetteh Nabrah (10022300142)", 14, False),
            ("", 8, False),
            ("Supervisor: Miss Ellen A. Abanga", 15, True),
            ("Faculty of Computational Sciences & Informatics (December 2026)", 13, False),
        ]:
            p = tf.add_paragraph()
            p.text = line
            for r in p.runs:
                r.font.size = Pt(sz)
                r.font.bold = bold
                r.font.name = "Times New Roman"

    # SLIDE 2: OUTLINE (Chapters 1 to 3 headings only)
    _add_content_slide(prs, "OUTLINE", [
        "BACKGROUND",
        "PROBLEM STATEMENT",
        "LITERATURE REVIEW",
        "OBJECTIVES",
        "METHODOLOGY",
        "SIGNIFICANCE",
        "INNOVATION",
        "REFERENCES",
    ], font_pt=18)

    # SLIDE 3: BACKGROUND
    _add_content_slide(prs, "BACKGROUND", [
        "Securing an internship requires matching classroom learning and workplace skills to what employers actually expect (Iwara, 2025; Portocarrero Ramos et al., 2025).",
        "In Ghana, studies point to a clear gap between how graduates rate their own skills and how employers assess their readiness at work (Omane-Adjekum, 2026).",
        "Internships bridge academic theory and workplace practice (Al-Abri et al., 2024; Gutiérrez-Pulido & Orozco-Rodríguez, 2025).",
        "InternMetric is built for ALL undergraduate students across all 4 Faculties at Academic City University (21 programmes) as a companion to Career Services.",
    ], font_pt=16)

    # SLIDE 4: PROBLEM STATEMENT
    _add_content_slide(prs, "PROBLEM STATEMENT", [
        "Undergraduates often apply for internships without knowing which skills on their CV meet employer requirements or where their main gaps lie.",
        "Existing employability models (Haque et al., 2024; Nouib et al., 2025) predict post-graduation hiring outcomes rather than guiding current students before applying.",
        "Generic job boards act like 'black boxes', rarely explaining why a role was suggested and unfairly treating unmentioned CV skills as weaknesses.",
        "Academic City undergraduates need one transparent web portal that reads their CV, links gaps to ACity courses, and filters realistic Ghanaian and sponsored international internships.",
    ], font_pt=16)

    # SLIDE 5: LITERATURE REVIEW
    _add_content_slide(prs, "LITERATURE REVIEW", [
        "Workplace Frameworks: National Association of Colleges and Employers (NACE, 2024) defines 8 universal skills applicable to every undergraduate degree.",
        "Competency Recommenders: CARIA (Seesukong et al., 2024) and Angskun et al. (2025) prove skill-gap matching works, but rely on manual typing and do not parse CVs.",
        "Explainable & Responsible AI: Manganello et al. (2025), Tang et al. (2025), and NIST AI RMF (Tabassi, 2023) emphasize privacy, human review, and clear explanations.",
        "Research Gap: No existing system unites multi-faculty CV reading, four-state gap fairness, Academic City course advice, and sponsorship gating in one portal.",
    ], font_pt=16)

    # SLIDE 6: OBJECTIVES
    _add_content_slide(prs, "OBJECTIVES", [
        "Aim: Design, build, and verify InternMetric, a fully functional web system that assesses employability skills, detects gaps, and recommends suitable internships with clear reasons.",
        "Objective 1: Model 23 competencies (8 universal NACE + 15 multi-faculty skills) and parse PDF/DOCX/TXT CVs in memory with quoted proof.",
        "Objective 2: Build a fair four-state gap checker (Matched, Gap, No Evidence, Not Stated) linked to official Academic City University courses.",
        "Objective 3: Rank curated and live internships via hybrid scoring (5-fold CV R² >= 0.90) with clear justifications verified by automated tests.",
    ], font_pt=15)

    # SLIDE 7: METHODOLOGY
    _add_content_slide(prs, "METHODOLOGY", [
        "Web Stack: Python REST server (app.py), SQLite, scikit-learn, PBKDF2 + Google Sign-In, and a clean flat Academic City web interface deployed on Render.",
        "In-Memory CV Reading: Parses PDF/DOCX/TXT CVs across all 21 ACity undergraduate majors with quoted skill proof; files and phone numbers are never saved.",
        "Hybrid Scoring (75% Rubric + 25% ML): Combines Skill Match (45%), NACE Readiness (20%), TF-IDF text similarity (20%), Eligibility (15%), and Gradient Boosting.",
        "Verification Plan: 13 automated tests, 5-fold CV (1,800 pairs), 6 synthetic profiles, 3 templated CVs, plus 962 real resumes and 300 live job postings.",
    ], font_pt=15)

    # SLIDE 8: SIGNIFICANCE
    _add_content_slide(prs, "SIGNIFICANCE", [
        "Campus-Wide Reach: Supports every Academic City undergraduate across Computational Sciences, Engineering, Business, and Communication Arts.",
        "Supports Career Services: Prepares students with clear CV insights and skill-gap reports before they meet career advisers or apply.",
        "Clear & Beginner-Friendly: Visual NACE radar charts, progress bars, quoted CV proof, and printable reports require zero technical background.",
        "Accessible Anywhere: Packaged with render.yaml for free HTTPS web hosting so students can open InternMetric on any phone or laptop.",
    ], font_pt=16)

    # SLIDE 9: INNOVATION
    _add_content_slide(prs, "INNOVATION", [
        "Four-State Gap Fairness: Strictly separates Matched, Confirmed Gap, No Evidence (unassessed), and Not Stated (undisclosed by employer), never penalizing omitted CV skills.",
        "Curriculum-Linked Course Guide: Automatically maps each student's biggest skill gaps to exact Academic City University courses across all four faculties.",
        "International Mobility & Sponsorship Policy: Roles inside Ghana allow all work modes; overseas roles are Eligible ONLY if Global Remote or Fully Sponsored (flights, housing, food, allowance).",
        "Diverse Opportunity Pool: Unites 60 curated roles (startups, companies, UN/NGOs, research labs, universities) with real-time live public job feeds.",
    ], font_pt=15)

    # SLIDE 10: REFERENCES
    _add_content_slide(prs, "REFERENCES", [
        "Academic City University. (n.d.). Career services. https://acity.edu.gh/student-life/career-services/",
        "Angskun, T., Seesukong, S., & Angskun, J. (2025). Improving employment opportunities by recommending student careers based on employability skills. ICMET '24, 64–70.",
        "Guan, Z., et al. (2025). JobFormer: Skill-aware job recommendation with semantic-enhanced Transformer. ACM TKDD, 19(1), Article 18.",
        "Iwara, I. O. (2025). Graduate employability in Africa. Sustainability, 17(10), Article 4628.",
        "Manganello, F., et al. (2025). Machine learning for post-diploma educational and career guidance. Frontiers in Education, 10, Article 1578979.",
        "National Association of Colleges and Employers. (2024). Career readiness competencies.",
        "Omane-Adjekum, C. (2026). Employability and work performance of accounting education graduates in Ghana. Discover Education, 5, Article 132.",
        "Seesukong, S., et al. (2024). CARIA: A personalized career recommender based on individual competency similarity measure. IJICTE, 20(1), 1–24.",
        "Tabassi, E. (2023). Artificial intelligence risk management framework (NIST AI 100-1). | Tang, F., et al. (2025). Explainable person-job recommendations. Frontiers in AI, 8.",
    ], font_pt=11)

    # SLIDE 11: Official End Slide
    s11 = prs.slides.add_slide(prs.slide_layouts[13])
    for sh in s11.shapes:
        if sh.has_text_frame:
            sh.text_frame.text = "THANK YOU!\nLive InternMetric Demo & Questions"
            break

    # SLIDE 12 (Extra Slide 1 of 2): Turnitin Similarity Report Placeholder
    _add_content_slide(prs, "TURNITIN SIMILARITY REPORT (MAX ≤ 20%)", [
        "[INSERT FULL SCREENSHOT OF YOUR OFFICIAL TURNITIN SIMILARITY REPORT HERE]",
        "Requirement (Coordinator Notice #6 & #7): Maximum Similarity Index must not exceed 20%.",
        "Ensure the document title, date, and overall similarity percentage are clearly visible before submitting on Tuesday, 8th December 2026 (before 8:00 PM).",
    ], font_pt=16)

    # SLIDE 13 (Extra Slide 2 of 2): Turnitin AI Writing Report Placeholder
    _add_content_slide(prs, "TURNITIN AI WRITING REPORT (MAX ≤ 20%)", [
        "[INSERT FULL SCREENSHOT OF YOUR OFFICIAL TURNITIN AI WRITING REPORT HERE]",
        "Requirement (Coordinator Notice #6 & #7): Maximum AI-generated percentage must not exceed 20%.",
        "Place this alongside Slide 12 as the extra 2 Turnitin slides.",
    ], font_pt=16)

    # Enforce Times New Roman on every text run across all slides
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    para.font.name = "Times New Roman"
                    for run in para.runs:
                        run.font.name = "Times New Roman"

    prs.save(OUT_PPTX)
    print(f"Created Chapters 1 to 3 Defense Deck: {OUT_PPTX} (Slides: {len(prs.slides)})")


if __name__ == "__main__":
    build_ch1_to_3_docx()
    build_ch1_to_3_pptx()
