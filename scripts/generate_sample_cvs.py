"""
Generate all InternMetric sample student CVs (`static/samples/`) using the
official Academic City University Career Services 1-page CV layout template
(Times New Roman / serif typography, centered uppercase name + contact bar,
bold underlined section headers with full-width rules: EDUCATION, PROJECT
EXPERIENCE, SKILLS & CERTIFICATIONS, EXTRA-CURRICULARS, OTHER INTERESTS).
"""

import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLES_DIR = os.path.join(ROOT, "static", "samples")

PROFILES = [
    {
        "basename": "kwame_amankwah_cs",
        "formats": ["pdf", "docx"],
        "name": "KWAME AGYEMAN AMANKWAH",
        "contact_line1": "Haatso, Accra | kwame.amankwah@acity.edu.gh | linkedin.com/in/kwame-amankwah-cs | +23324 555 0142 |",
        "contact_line2": "GitHub.com/KwameAmankwahDev | https://kwame-amankwah-portfolio.surge.sh/",
        "university": "Academic City University (currently enrolled)",
        "uni_loc": "Accra, Ghana",
        "degree": "B.Sc. Computer Science (Level 300)",
        "uni_date_gpa": "Since Jan 2024 to date; GPA: 3.62/4.0",
        "hs_name": "Prempeh College",
        "hs_loc": "Kumasi, Ghana",
        "hs_prog": "WASSCE General Science",
        "hs_date": "Jan 2020 – Jan 2023",
        "projects": [
            {
                "title": "Campus Library REST API & Search Engine",
                "date_loc": "Oct 2025, Accra, Ghana",
                "bullets": [
                    "Built a Python and Flask REST API backed by PostgreSQL and SQL queries to index 4,500+ academic books.",
                    "Implemented automated unit tests, GitHub Actions CI workflows, and Docker containerization for reliable deployment.",
                    "Applied Object-Oriented Programming (OOP) and data structures to reduce catalogue search latency by 40%.",
                ],
            },
            {
                "title": "Student Attendance Analytics Dashboard",
                "date_loc": "Jan 2026, Accra, Ghana",
                "bullets": [
                    "Designed a data analytics and machine learning pipeline using Python, pandas, and scikit-learn to flag attendance drops.",
                    "Built clean SQL reporting views and technical documentation for faculty advisers to review trends quickly.",
                ],
            },
        ],
        "tech_skills": [
            ("Programming Languages:", "Python, Java, C++, SQL, HTML, CSS & JavaScript"),
            ("Core Concepts:", "Object-Oriented Programming (OOP), Data Structures & Algorithms, REST APIs, Machine Learning"),
            ("Database & Tools:", "PostgreSQL, MySQL, SQLite, Docker, Linux, Git & GitHub"),
            ("Software Development:", "Code Review, Software Design, Debugging, Unit Testing"),
        ],
        "soft_skills": [
            "Analytical Thinking & Critical Problem Solving",
            "Team Collaboration & Cross-Functional Leadership",
            "Time Management & Technical Documentation",
        ],
        "certifications": [
            ("AWS Cloud Foundations - Academy Course (2025)", "Skills: Cloud Architecture, Linux Deployment, Security Basics"),
            ("JPMorgan Chase - Software Engineering Job Simulation (Forage) - Oct 2025", "Skills: Python Debugging, Code Review, REST Integration"),
        ],
        "extracurriculars": [
            ("Member, Google Developers Club", "2024 - to date, Haatso, Ghana",
             "Collaborated with student teams in coding workshops and mentored junior students in Python and Git."),
            ("Secretary, Academic City Coding & Robotics Society", "2025 - to date, Haatso, Ghana",
             "Organized technical talks and inclusive community outreach sessions for undergraduate developers."),
        ],
        "interests": [
            ("Open-Source Software", "Contributing bug fixes and documentation to community Python tools.", "2024 - to date, Academic City University"),
            ("Technology Reading", "Following software architecture and applied AI engineering articles.", "2024 - to date, Academic City University"),
        ],
    },
    {
        "basename": "richard_homiah_it",
        "formats": ["docx"],
        "name": "RICHARD FIIFI HOMIAH",
        "contact_line1": "East Legon, Accra | richard.homiah@acity.edu.gh | linkedin.com/in/richard-homiah-dev | +23320 555 0198 |",
        "contact_line2": "GitHub.com/RichardHomiahWeb | https://richard-homiah-ui.surge.sh/",
        "university": "Academic City University (currently enrolled)",
        "uni_loc": "Accra, Ghana",
        "degree": "B.Sc. Information Technology (Level 200)",
        "uni_date_gpa": "Since Jan 2025 to date; GPA: 3.15/4.0",
        "hs_name": "Mfantsipim School",
        "hs_loc": "Cape Coast, Ghana",
        "hs_prog": "WASSCE General Science",
        "hs_date": "Jan 2021 – Jan 2024",
        "projects": [
            {
                "title": "Academic City Hostel & Event Portal (Web Application)",
                "date_loc": "Nov 2025, Accra, Ghana",
                "bullets": [
                    "Built a responsive frontend web application using HTML5, CSS3, JavaScript, and React components.",
                    "Designed user-friendly wireframes and interactive UI prototypes in Figma to simplify student event sign-ups.",
                    "Collaborated with a 3-person student team using Git and GitHub pull requests to deliver on schedule.",
                ],
            },
            {
                "title": "Personal Portfolio & Tech Blog",
                "date_loc": "Feb 2026, Accra, Ghana",
                "bullets": [
                    "Created a mobile-friendly web layout with accessible typography, dark mode toggle, and fast page load times.",
                    "Documented setup steps and user guides clearly for peer review.",
                ],
            },
        ],
        "tech_skills": [
            ("Web Technologies:", "HTML5, CSS3, JavaScript, React, Responsive UI Design"),
            ("Design & Tools:", "Figma, Wireframing, Prototyping, Git & GitHub, VS Code"),
            ("Core Concepts:", "Frontend Web Development, UI/UX Usability, Basic SQL"),
        ],
        "soft_skills": [
            "Creative Problem Solving & User Empathy",
            "Team Collaboration & Clear Communication",
            "Reliability & Attention to Detail",
        ],
        "certifications": [
            ("Meta - Introduction to Front-End Development (Coursera) - Sep 2025", "Skills: HTML, CSS, JavaScript, UI Frameworks"),
            ("Google UX Design Foundations - Dec 2025", "Skills: Wireframing, Accessibility, Usability Testing"),
        ],
        "extracurriculars": [
            ("Member, Google Developers Club", "2025 - to date, Haatso, Ghana",
             "Participated in frontend web jams and hands-on UI/UX workshops with fellow undergraduates."),
            ("Volunteer, Campus Media & Design Team", "2025 - to date, Haatso, Ghana",
             "Designed digital posters and web banners for student association events."),
        ],
        "interests": [
            ("UI/UX Design Trends", "Studying clean web layouts and accessible interface design.", "2025 - to date, Academic City University"),
            ("Football", "Playing intramural matches to strengthen teamwork and focus.", "2025 - to date, Academic City University"),
        ],
    },
    {
        "basename": "reginald_nabrah_cs",
        "formats": ["pdf"],
        "name": "REGINALD JUSTIN TETTEH NABRAH",
        "contact_line1": "Haatso, Accra | reginald.nabrah@acity.edu.gh | linkedin.com/in/reginald-tetteh-nabrah | +23320 849 5990 |",
        "contact_line2": "GitHub.com/JustinTetteh049 | https://reginaldjustintettehnabrah-portfolio.surge.sh/",
        "university": "Academic City University (currently enrolled)",
        "uni_loc": "Accra, Ghana",
        "degree": "B.Sc. Computer Science (Level 300)",
        "uni_date_gpa": "Since Jan 2024 to date; GPA: 3.0/4.0",
        "hs_name": "Accra Academy",
        "hs_loc": "Accra, Ghana",
        "hs_prog": "WASSCE Business",
        "hs_date": "Jan 2021 – Jan 2023",
        "projects": [
            {
                "title": "Online Shopping Cart (Console Application)",
                "date_loc": "Oct 2024, Accra, Ghana",
                "bullets": [
                    "Built a command-line shopping cart system utilizing structs and STL containers for data handling.",
                    "Implemented menu-driven interface supporting item addition, deletion, and cart total computation.",
                    "Applied Object-Oriented Programming (OOP) principles to improve maintainability and scalability.",
                ],
            },
            {
                "title": "GPA Calculator System",
                "date_loc": "Jan 2025, Accra, Ghana",
                "bullets": [
                    "Designed and built a desktop-based GPA calculator supporting both 4.0 scale and percentage grading systems.",
                    "Implemented modular object-oriented architecture with automated credit-hour tracking for student progress.",
                ],
            },
        ],
        "tech_skills": [
            ("Programming Languages:", "Java, Python, C++, Programming in C, HTML, CSS & JavaScript"),
            ("Core Concepts:", "Object-Oriented Programming (OOP), Data Structures & Algorithms, Financial Modeling, CLI Development"),
            ("Database & Tools:", "MySQL, NetBeans IDE, Git & GitHub"),
            ("Software Development:", "Code Review, Software Design, Debugging, Application Testing"),
        ],
        "soft_skills": [
            "Analytical Thinking & Problem Solving",
            "Team Collaboration & Emotional Intelligence",
            "Communication & Technical Documentation",
        ],
        "certifications": [
            ("Electronic Arts - Software Engineering Job Simulation (Forage) - Oct 2025", "Skills: Code Review, Game Development, Object-Oriented Design"),
            ("Bank of America - Global Markets Sales & Trading Analyst Simulation (Forage) - Oct 2025", "Skills: Market Analysis, Data Analysis, Business Process Improvement"),
            ("Project Management Job Simulation (Forage) - Sep 2025", "Skills: Project Planning, Project Coordination, Portfolio Management"),
        ],
        "extracurriculars": [
            ("Member, Business Club", "2024 - to date, Haatso, Ghana",
             "Collaborated with student teams to develop and present business case analyses, strengthening analytical thinking."),
            ("Member, Google Developers Club & Robotics Club", "2024 - to date, Haatso, Ghana",
             "Participated in hands-on coding workshops and contributed to building and testing robotics prototypes."),
        ],
        "interests": [
            ("Snooker", "Playing competitively to develop focus, strategic thinking, and precision under pressure.", "2024 - to date, Academic City University"),
            ("Technology Reading", "Staying updated on software engineering trends and emerging technologies.", "2024 - to date, Academic City University"),
        ],
    },
]


def _add_bottom_border(p) -> None:
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "000000")
    pBdr.append(bottom)
    pPr.append(pBdr)


def _set_no_table_borders(tbl) -> None:
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "none")
        borders.append(el)
    tblPr.append(borders)


def _build_docx(prof: dict, out_path: str) -> None:
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.55)
        sec.bottom_margin = Inches(0.55)
        sec.left_margin = Inches(0.65)
        sec.right_margin = Inches(0.65)

    right_tab = Inches(7.2)

    def add_line(text="", bold=False, italic=False, size=9.5, align=WD_ALIGN_PARAGRAPH.LEFT,
                 space_before=0, space_after=1.5, left_indent=0.0):
        p = doc.add_paragraph()
        p.alignment = align
        pf = p.paragraph_format
        pf.space_before = Pt(space_before)
        pf.space_after = Pt(space_after)
        pf.line_spacing = 1.08
        if left_indent:
            pf.left_indent = Inches(left_indent)
        if text:
            r = p.add_run(text)
            r.font.name = "Times New Roman"
            r.font.size = Pt(size)
            r.bold = bold
            r.italic = italic
        return p

    def add_section(title: str):
        p = add_line("", space_before=7, space_after=3)
        r = p.add_run(title)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.bold = True
        r.underline = True
        _add_bottom_border(p)

    def add_lr(left_text: str, right_text: str, left_bold=False, left_italic=False,
               right_italic=False, size=9.5, space_before=2, space_after=1, left_indent=0.0):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(space_before)
        pf.space_after = Pt(space_after)
        pf.line_spacing = 1.08
        if left_indent:
            pf.left_indent = Inches(left_indent)
        pf.tab_stops.add_tab_stop(right_tab, WD_TAB_ALIGNMENT.RIGHT)
        r1 = p.add_run(left_text)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(size)
        r1.bold = left_bold
        r1.italic = left_italic
        r2 = p.add_run(f"\t{right_text}")
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(size)
        r2.italic = right_italic
        return p

    # Header
    add_line(prof["name"], bold=True, size=13.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_line(prof["contact_line1"], size=9.0, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=1)
    p_c2 = add_line(prof["contact_line2"], size=9.0, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    for r in p_c2.runs:
        r.font.color.rgb = RGBColor(0x11, 0x44, 0x88)

    # EDUCATION
    add_section("EDUCATION")
    add_lr(prof["university"], prof["uni_loc"], left_bold=True)
    add_lr(prof["degree"], prof["uni_date_gpa"], space_before=0, space_after=4)
    add_lr(prof["hs_name"], prof["hs_loc"], left_bold=True)
    add_lr(prof["hs_prog"], prof["hs_date"], space_before=0, space_after=3)

    # PROJECT EXPERIENCE
    add_section("PROJECT EXPERIENCE")
    for pr in prof["projects"]:
        add_lr(pr["title"], pr["date_loc"], left_bold=True, space_before=3, space_after=1)
        for b in pr["bullets"]:
            add_line(f"- {b}", size=9.3, space_after=1.5, left_indent=0.12)

    # SKILLS & CERTIFICATIONS (2-column layout matching template)
    add_section("SKILLS & CERTIFICATIONS")
    tbl = doc.add_table(rows=3, cols=2)
    _set_no_table_borders(tbl)
    rows_data = [
        ("Technical Skills:", prof["tech_skills"], "kv"),
        ("Soft Skills:", prof["soft_skills"], "list"),
        ("Certifications:", prof["certifications"], "cert"),
    ]
    for idx, (label, content, kind) in enumerate(rows_data):
        c0, c1 = tbl.rows[idx].cells
        c0.width = Inches(1.35)
        c1.width = Inches(5.85)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(2)
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(label)
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(9.3)
        r0.bold = True

        first = True
        if kind == "kv":
            for k, v in content:
                p = c1.paragraphs[0] if first else c1.add_paragraph()
                first = False
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.06
                rk = p.add_run(f"{k} ")
                rk.font.name = "Times New Roman"; rk.font.size = Pt(9.2); rk.bold = True; rk.italic = True
                rv = p.add_run(v)
                rv.font.name = "Times New Roman"; rv.font.size = Pt(9.2); rv.italic = True
        elif kind == "list":
            for item in content:
                p = c1.paragraphs[0] if first else c1.add_paragraph()
                first = False
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                r = p.add_run(item)
                r.font.name = "Times New Roman"; r.font.size = Pt(9.2); r.italic = True
        elif kind == "cert":
            for title, skills in content:
                p = c1.paragraphs[0] if first else c1.add_paragraph()
                first = False
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after = Pt(0.5)
                rt = p.add_run(title)
                rt.font.name = "Times New Roman"; rt.font.size = Pt(9.2); rt.bold = True; rt.italic = True
                ps = c1.add_paragraph()
                ps.paragraph_format.space_before = Pt(0)
                ps.paragraph_format.space_after = Pt(1.5)
                rs = ps.add_run(skills)
                rs.font.name = "Times New Roman"; rs.font.size = Pt(9.1); rs.italic = True

    # EXTRA-CURRICULARS
    add_section("EXTRA-CURRICULARS")
    for role, date_loc, desc in prof["extracurriculars"]:
        add_lr(f"- {role}", date_loc, left_bold=True, space_before=2.5, space_after=1)
        add_line(f"- {desc}", size=9.2, space_after=2, left_indent=0.22)

    # OTHER INTERESTS
    add_section("OTHER INTERESTS")
    for topic, desc, date_loc in prof["interests"]:
        add_lr(f"- {topic} - {desc}", date_loc, left_bold=False, size=9.2, space_before=2, space_after=1.5)

    doc.save(out_path)


def _build_pdf(prof: dict, out_path: str) -> None:
    plt.rcParams["font.family"] = "serif"
    with PdfPages(out_path) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.patch.set_facecolor("white")

        L, R = 0.075, 0.925
        y = 0.945

        # Header
        fig.text(0.5, y, prof["name"], fontsize=13.5, weight="bold", ha="center", color="#000000")
        y -= 0.019
        fig.text(0.5, y, prof["contact_line1"], fontsize=8.4, ha="center", color="#111111")
        y -= 0.015
        fig.text(0.5, y, prof["contact_line2"], fontsize=8.4, ha="center", color="#114488")
        y -= 0.024

        def section(title: str):
            nonlocal y
            fig.text(L, y, title, fontsize=9.8, weight="bold", color="#000000")
            line = plt.Line2D([L, R], [y - 0.004, y - 0.004], color="#000000", linewidth=0.9)
            fig.add_artist(line)
            y -= 0.020

        # EDUCATION
        section("EDUCATION")
        fig.text(L, y, prof["university"], fontsize=9.2, weight="bold")
        fig.text(R, y, prof["uni_loc"], fontsize=9.2, ha="right")
        y -= 0.015
        fig.text(L, y, prof["degree"], fontsize=9.1)
        fig.text(R, y, prof["uni_date_gpa"], fontsize=9.1, ha="right")
        y -= 0.020
        fig.text(L, y, prof["hs_name"], fontsize=9.2, weight="bold")
        fig.text(R, y, prof["hs_loc"], fontsize=9.2, ha="right")
        y -= 0.015
        fig.text(L, y, prof["hs_prog"], fontsize=9.1)
        fig.text(R, y, prof["hs_date"], fontsize=9.1, ha="right")
        y -= 0.026

        # PROJECT EXPERIENCE
        section("PROJECT EXPERIENCE")
        for pr in prof["projects"]:
            fig.text(L, y, pr["title"], fontsize=9.2, weight="bold")
            fig.text(R, y, pr["date_loc"], fontsize=9.0, ha="right")
            y -= 0.015
            for b in pr["bullets"]:
                for i, ln in enumerate(textwrap.wrap(b, width=96)):
                    prefix = "- " if i == 0 else "  "
                    fig.text(L + 0.012, y, f"{prefix}{ln}", fontsize=8.8, color="#111111")
                    y -= 0.014
            y -= 0.008

        # SKILLS & CERTIFICATIONS
        section("SKILLS & CERTIFICATIONS")
        col_val = L + 0.165
        fig.text(L, y, "Technical Skills:", fontsize=9.0, weight="bold")
        for k, v in prof["tech_skills"]:
            wrapped = textwrap.wrap(f"{k} {v}", width=82)
            for ln in wrapped:
                fig.text(col_val, y, ln, fontsize=8.7, style="italic")
                y -= 0.014
        y -= 0.005

        fig.text(L, y, "Soft Skills:", fontsize=9.0, weight="bold")
        for s in prof["soft_skills"]:
            fig.text(col_val, y, s, fontsize=8.7, style="italic")
            y -= 0.014
        y -= 0.005

        fig.text(L, y, "Certifications:", fontsize=9.0, weight="bold")
        for title, skills in prof["certifications"]:
            fig.text(col_val, y, title, fontsize=8.7, weight="bold", style="italic")
            y -= 0.014
            fig.text(col_val, y, skills, fontsize=8.6, style="italic")
            y -= 0.015
        y -= 0.012

        # EXTRA-CURRICULARS
        section("EXTRA-CURRICULARS")
        for role, date_loc, desc in prof["extracurriculars"]:
            fig.text(L, y, f"- {role}", fontsize=9.0, weight="bold")
            fig.text(R, y, date_loc, fontsize=8.8, ha="right")
            y -= 0.015
            for i, ln in enumerate(textwrap.wrap(desc, width=92)):
                prefix = "- " if i == 0 else "  "
                fig.text(L + 0.022, y, f"{prefix}{ln}", fontsize=8.7)
                y -= 0.014
            y -= 0.007

        # OTHER INTERESTS
        section("OTHER INTERESTS")
        for topic, desc, date_loc in prof["interests"]:
            wrapped = textwrap.wrap(f"- {topic} - {desc}", width=74)
            fig.text(R, y, date_loc, fontsize=8.6, ha="right")
            for ln in wrapped:
                fig.text(L, y, ln, fontsize=8.7)
                y -= 0.014
            y -= 0.005

        pdf.savefig(fig)
        plt.close(fig)


def main() -> None:
    os.makedirs(SAMPLES_DIR, exist_ok=True)
    for prof in PROFILES:
        if "docx" in prof["formats"]:
            out_docx = os.path.join(SAMPLES_DIR, f"{prof['basename']}.docx")
            _build_docx(prof, out_docx)
            print(f"Generated DOCX: {out_docx}")
        if "pdf" in prof["formats"]:
            out_pdf = os.path.join(SAMPLES_DIR, f"{prof['basename']}.pdf")
            _build_pdf(prof, out_pdf)
            print(f"Generated PDF:  {out_pdf}")


if __name__ == "__main__":
    main()
