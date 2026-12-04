# Datasets Used (Strictly Within Project Scope)

In accordance with the Academic City University Final Year Project thesis scope (no student surveys, no interviews, and no real-world employment outcome prediction), this project uses three categories of data:

1. **Curated & Live Public Internship Postings:**
   - **60 curated Ghanaian and international internship postings** (`engine/seed_data.py`) spanning startups, companies, UN/NGOs, research laboratories, universities, and open-source foundations.
   - **`arbeitnow_live_jobs.json` (300 live public job postings):** Real public job-board snapshot used to verify automated mapping into the system's 23-competency multi-faculty taxonomy (**97.0% coverage — 291/300 postings mapped**).
2. **Real Public Resume Corpus (CV NLP Validation):**
   - **`UpdatedResumeDataSet.csv` (962 real resumes across 25 career categories):** Used exclusively to validate the TF-IDF + NLP resume text pipeline (**99.38% 5-fold CV accuracy, Macro-F1 = 0.9937**).
3. **Synthetic Academic City Profiles & Sample CVs (Functional Testing):**
   - **6 synthetic undergraduate profiles (`SYN-01`–`SYN-06`)**, **3 sample CVs (`static/samples/`)**, and **1,800 stratified synthetic student–internship pairs** used for reproducible unit testing and 5-fold cross-validation of the Gradient Boosting fit regressor ($R^2 = 0.9848$, MAE = 1.66).

*Note: Large raw CSV/JSON files in `datasets/` are excluded from Git via `.gitignore` so the repository stays lightweight.*
