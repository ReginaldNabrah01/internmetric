"""
Academic City University BSc. Computer Science Official Curriculum Map.

Maps competencies to official Academic City University undergraduate courses
(Years 1-4, Semesters 1-8) so the AI Advisor can recommend exact ACity courses
to close identified competency gaps.
"""

from typing import Dict, List

COMPETENCY_TO_ACITY_COURSES: Dict[str, List[str]] = {
    "tech_python": [
        "Introduction to Programming with Python (Year 1, Sem 1)",
        "Data Structures and Algorithms (Year 2, Sem 3)",
    ],
    "tech_web_dev": [
        "Web Technologies (Year 3, Sem 6)",
        "Object-Oriented System Design (Year 3, Sem 5)",
    ],
    "tech_sql_databases": [
        "Database Systems (Year 3, Sem 5)",
    ],
    "tech_data_analytics": [
        "Data Analysis using MS Excel (Year 1, Sem 1)",
        "Probability, Statistics and Reliability with MATLAB (Year 2, Sem 4)",
    ],
    "tech_machine_learning": [
        "Applied Linear Algebra with MATLAB (Year 2, Sem 3)",
        "Emerging Technologies: AI & Machine Learning Elective (Year 4)",
    ],
    "tech_software_eng": [
        "Software Engineering (Year 3, Sem 6)",
        "Programming with Java (Year 2, Sem 4)",
        "Object-Oriented Programming with C++ (Year 3, Sem 6)",
    ],
    "tech_cloud_devops": [
        "Operating Systems (Year 3, Sem 5)",
        "Distributed Computing (Year 3, Sem 6)",
    ],
    "tech_cybersecurity": [
        "Computer Networks (Year 3, Sem 5)",
        "Emerging Technologies: Cybersecurity Elective (Year 4)",
    ],
    "tech_ui_ux": [
        "Computer Graphics and Multimedia (Year 3, Sem 6)",
        "Human-Computer Interaction Elective (Year 3/4)",
    ],
    "tech_mobile_dev": [
        "Mobile Computing Elective (Year 3/4)",
        "Software Engineering (Year 3, Sem 6)",
    ],
    "tech_business_analysis": [
        "Project Management, Engineering Economics & Risk Analysis (Year 4)",
        "Fundamentals of Innovation & Entrepreneurship I & II (Year 2)",
    ],
    "dom_engineering_cad": [
        "Engineering Drawing & CAD (Faculty of Engineering, Year 1/2)",
        "Introduction to Electrical, Mechanical & Biomedical Systems (Year 2)",
    ],
    "dom_finance_accounting": [
        "Principles of Financial Accounting & Corporate Finance (Faculty of Business)",
        "Managerial Economics & Financial Reporting (Year 2/3)",
    ],
    "dom_marketing_comms": [
        "Principles of Marketing, Advertising & Public Relations (Faculty of Business / Comm. Arts)",
        "Digital Media Production & Strategic Communication (Year 2/3)",
    ],
    "dom_hr_operations": [
        "Human Resource Management & Organizational Behaviour (Faculty of Business)",
        "Operations & Project Management (Year 3/4)",
    ],
    "nace_communication": [
        "Communication Skills (Year 1, Sem 1)",
        "Text and Meaning (Year 1, Sem 2)",
    ],
    "nace_critical_thinking": [
        "Logic and Critical Thinking (Year 1, Sem 2)",
        "Design and Analysis of Algorithms (Year 2, Sem 4)",
    ],
    "nace_leadership": [
        "Leadership Seminar I (Year 2, Sem 4)",
        "Leadership Seminar II (Year 3, Sem 5)",
    ],
    "nace_career_self_dev": [
        "Fundamentals of Innovation & Entrepreneurship Seminar I & II (Year 1)",
        "Industry Internship & Capstone Project (Year 4)",
    ],
    "nace_teamwork": [
        "Software Engineering Team Project (Year 3, Sem 6)",
        "Fundamentals of Innovation & Entrepreneurship II (Year 2, Sem 4)",
    ],
    "nace_professionalism": [
        "Technology and Society (Year 1, Sem 2)",
        "Research Methods in Computing (Year 3, Sem 6)",
    ],
    "nace_equity_inclusion": [
        "African Studies (Year 2, Sem 3)",
        "Technology and Society (Year 1, Sem 2)",
    ],
    "nace_technology": [
        "Introduction to Programming with Python (Year 1, Sem 1)",
        "Web Technologies (Year 3, Sem 6)",
    ],
}


def courses_for_competency(code: str) -> List[str]:
    return COMPETENCY_TO_ACITY_COURSES.get(code, [])
