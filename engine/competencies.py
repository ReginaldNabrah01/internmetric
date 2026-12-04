"""
Competency taxonomy and proficiency scale for the AI-Based Employability
Assessment and Internship Recommendation System.

Grounded in the NACE Career Readiness Competencies (2024) and undergraduate
Computing & Informatics technical skill domains at Academic City University.
"""

from dataclasses import dataclass
from typing import Dict, List

PROFICIENCY_LABELS: Dict[int, str] = {
    0: "No Evidence / Unassessed",
    1: "Novice (Awareness)",
    2: "Developing (Foundational)",
    3: "Proficient (Applied)",
    4: "Advanced (Independent)",
}


@dataclass(frozen=True)
class CompetencyDefinition:
    code: str
    name: str
    category: str  # "NACE" or "TECHNICAL"
    description: str


NACE_COMPETENCIES: List[CompetencyDefinition] = [
    CompetencyDefinition(
        code="nace_career_self_dev",
        name="Career & Self-Development",
        category="NACE",
        description="Proactively develop oneself and one's career through continual personal and professional learning, awareness of strengths and limitations, and networking.",
    ),
    CompetencyDefinition(
        code="nace_communication",
        name="Communication",
        category="NACE",
        description="Clearly and effectively exchange information, ideas, facts, and perspectives with persons inside and outside of an organization.",
    ),
    CompetencyDefinition(
        code="nace_critical_thinking",
        name="Critical Thinking",
        category="NACE",
        description="Identify and respond to needs based upon an understanding of situational context and logical analysis of relevant information.",
    ),
    CompetencyDefinition(
        code="nace_equity_inclusion",
        name="Equity & Inclusion",
        category="NACE",
        description="Demonstrate the awareness, attitude, knowledge, and skills required to equitably engage and include people from different local and global cultures.",
    ),
    CompetencyDefinition(
        code="nace_leadership",
        name="Leadership",
        category="NACE",
        description="Recognize and capitalize on personal and team strengths to achieve organizational goals.",
    ),
    CompetencyDefinition(
        code="nace_professionalism",
        name="Professionalism",
        category="NACE",
        description="Knowing work environments differ greatly, understand and demonstrate effective work habits, and act in the interest of the larger community and workplace.",
    ),
    CompetencyDefinition(
        code="nace_teamwork",
        name="Teamwork",
        category="NACE",
        description="Build and maintain collaborative relationships to work effectively toward common goals, while appreciating diverse viewpoints and shared responsibilities.",
    ),
    CompetencyDefinition(
        code="nace_technology",
        name="Technology",
        category="NACE",
        description="Understand and leverage technologies ethically to enhance efficiencies, complete tasks, and accomplish goals.",
    ),
]

TECHNICAL_COMPETENCIES: List[CompetencyDefinition] = [
    CompetencyDefinition(
        code="tech_python",
        name="Python Programming",
        category="TECHNICAL",
        description="Writing clean, modular Python code for scripting, backend services, or data workflows.",
    ),
    CompetencyDefinition(
        code="tech_web_dev",
        name="Web Development (HTML/CSS/JS)",
        category="TECHNICAL",
        description="Building responsive frontend interfaces and web applications using modern web standards.",
    ),
    CompetencyDefinition(
        code="tech_sql_databases",
        name="SQL & Relational Databases",
        category="TECHNICAL",
        description="Designing schemas, writing analytical queries, and managing relational databases.",
    ),
    CompetencyDefinition(
        code="tech_data_analytics",
        name="Data Analysis & Visualization",
        category="TECHNICAL",
        description="Exploratory data analysis, statistical reasoning, and dashboard/chart reporting.",
    ),
    CompetencyDefinition(
        code="tech_machine_learning",
        name="Machine Learning & AI",
        category="TECHNICAL",
        description="Building, evaluating, and interpreting supervised/unsupervised ML or NLP models.",
    ),
    CompetencyDefinition(
        code="tech_software_eng",
        name="Software Engineering & Git",
        category="TECHNICAL",
        description="Version control with Git, modular design, unit testing, and collaborative code review.",
    ),
    CompetencyDefinition(
        code="tech_cloud_devops",
        name="Cloud & DevOps Fundamentals",
        category="TECHNICAL",
        description="Linux CLI, containerization, CI/CD pipelines, and cloud deployment basics.",
    ),
    CompetencyDefinition(
        code="tech_cybersecurity",
        name="Cybersecurity & Networking",
        category="TECHNICAL",
        description="Network protocols, secure coding principles, vulnerability assessment, and access control.",
    ),
    CompetencyDefinition(
        code="tech_ui_ux",
        name="UI/UX Design & Prototyping",
        category="TECHNICAL",
        description="User research, wireframing, Figma prototyping, and usability heuristics.",
    ),
    CompetencyDefinition(
        code="tech_mobile_dev",
        name="Mobile App Development",
        category="TECHNICAL",
        description="Developing cross-platform or native mobile applications (Flutter, React Native, Android).",
    ),
    CompetencyDefinition(
        code="tech_business_analysis",
        name="Business & Systems Analysis",
        category="TECHNICAL",
        description="Requirements gathering, process modeling, stakeholder communication, and KPI definition.",
    ),
    CompetencyDefinition(
        code="dom_engineering_cad",
        name="Engineering Design, CAD & Systems",
        category="TECHNICAL",
        description="CAD modeling, circuit/mechanical prototyping, biomedical instrumentation, and systems optimization.",
    ),
    CompetencyDefinition(
        code="dom_finance_accounting",
        name="Accounting, Finance & Financial Analysis",
        category="TECHNICAL",
        description="Financial reporting, auditing, budgeting, investment valuation, and corporate finance fundamentals.",
    ),
    CompetencyDefinition(
        code="dom_marketing_comms",
        name="Digital Marketing, PR & Media Production",
        category="TECHNICAL",
        description="Brand strategy, campaign analytics, journalism, public relations, and multimedia content production.",
    ),
    CompetencyDefinition(
        code="dom_hr_operations",
        name="HR, Operations & Project Management",
        category="TECHNICAL",
        description="Talent coordination, organizational workflows, supply-chain operations, and project scheduling.",
    ),
]

ALL_COMPETENCIES: List[CompetencyDefinition] = NACE_COMPETENCIES + TECHNICAL_COMPETENCIES
COMPETENCY_BY_CODE: Dict[str, CompetencyDefinition] = {
    c.code: c for c in ALL_COMPETENCIES
}
NACE_CODES: List[str] = [c.code for c in NACE_COMPETENCIES]
TECHNICAL_CODES: List[str] = [c.code for c in TECHNICAL_COMPETENCIES]
