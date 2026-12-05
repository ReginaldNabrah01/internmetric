# InternMetric - AI-Based Employability Assessment and Internship Recommendation System

**Academic City University, Ghana** - Faculty of Computational Sciences and Informatics (BSc Computer Science Final Year Project, 2027)  
**Authors:** Kwame Agyeman Amankwah, Richard Fiifi Homiah, Reginald Justin Tetteh Nabrah  
**Supervisor:** Miss Ellen A. Abanga

## Overview
**InternMetric** is a clean, student-friendly web application built for **all undergraduate students across all four faculties at Academic City University, Ghana** (21 undergraduate programmes). It complements Academic City Career Services by turning a student's CV into a clear employability breakdown, Academic City course recommendations, and ranked Ghanaian and international internships with transparent explanations.

## Key Features
1. **Student Authentication & Settings:** Salted PBKDF2-HMAC-SHA256 Sign In / Sign Up, Continue with Google, Light and Soft Dark themes, and profile photo upload inside the top-right account menu.
2. **In-Memory CV Parser (PDF, DOCX, TXT):** Extracts degree programme, year of study, CGPA, and quoted skill evidence across **23 competencies** (8 universal NACE Career Readiness Competencies + 15 multi-faculty domain skills). Uploaded files and contact details are never written to disk.
3. **Human-in-the-Loop Review & Four-State Gap Analysis:** Students confirm all suggested `0–4` skill ratings before matching. Requirements are labeled strictly as `Matched`, `Gap`, `No evidence` (unassessed - never penalized as a deficit), or `Not stated` (`Unavailable`).
4. **Course Guide & Hybrid AI Ranking:** Combines a transparent rubric (75%) with a trained `scikit-learn` Gradient Boosting Regressor (25%, 5-fold CV $R^2 = 0.9848$) across **60 curated Ghanaian & international internships + live public job feeds**, enforcing the **International Mobility & Sponsorship Policy** (roles outside Ghana must be **Global Remote** or **Fully Sponsored**).

## Run Locally
Double-click **`run_app.bat`** or run:
```powershell
.venv\Scripts\python.exe app.py
```
Then open **`http://127.0.0.1:8050`**.

## Run Automated Tests
```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```
*(13/13 unit & integration tests passing.)*

## Deployment
Configured for one-click cloud hosting on **Render.com** via `render.yaml` and `requirements.txt` (see `docs/DEPLOYMENT_GUIDE.md`).
