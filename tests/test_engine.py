"""
Automated Functional, CV Parsing, AI/ML, Live-Feed, and Recommendation Test Suite
for the AI-Based Employability Assessment and Internship Recommendation System.
"""

from datetime import date
import os
import tempfile
import unittest

from engine.acity_curriculum import courses_for_competency
from engine.advisor import generate_ai_advice
from engine.ai_model import get_ai_model_bundle, predict_ml_fit_score
from engine.auth import (
    change_password,
    get_user_by_token,
    google_signin,
    login_user,
    logout_token,
    signup_user,
    update_user_settings,
)
from engine.competencies import NACE_COMPETENCIES, TECHNICAL_COMPETENCIES
from engine.cv_parser import CVParseError, parse_cv_file, parse_cv_text
from engine.database import init_db, list_internships, list_profiles, save_internship, save_profile
from engine.live_feeds import _extract_posting_competencies, _infer_domain, _strip_html
from engine.matcher import assess_student_profile, recommend_internships
from engine.seed_data import SEED_INTERNSHIPS, SYNTHETIC_PROFILES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLES_DIR = os.path.join(ROOT, "static", "samples")


class TestEmployabilitySystem(unittest.TestCase):
    def setUp(self) -> None:
        self.profiles_by_id = {p["id"]: p for p in SYNTHETIC_PROFILES}

    def test_taxonomy_counts(self) -> None:
        """Verify NACE (8) and Multi-Faculty Domain/Technical (15) competency definitions load cleanly."""
        self.assertEqual(len(NACE_COMPETENCIES), 8)
        self.assertEqual(len(TECHNICAL_COMPETENCIES), 15)

    def test_database_initialization_and_persistence(self) -> None:
        """FT-01: Verify SQLite initialization, seeding, and custom record persistence."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_emp.db")
            init_db(db_path, seed=True)

            self.assertEqual(len(list_internships(db_path)), 60)
            self.assertEqual(len(list_profiles(db_path)), 6)

            save_profile(
                {
                    "id": "STU-TEST",
                    "name": "Test Student",
                    "program": "BSc Computer Science",
                    "year_of_study": 3,
                    "gpa": 3.4,
                    "competencies": {"tech_python": 3},
                },
                db_path,
            )
            self.assertEqual(len(list_profiles(db_path)), 7)

            custom_int = dict(SEED_INTERNSHIPS[0])
            custom_int["id"] = "INT-TEST"
            save_internship(custom_int, db_path)
            self.assertEqual(len(list_internships(db_path)), 61)

    def test_incomplete_profile_distinguishes_no_evidence_from_gap(self) -> None:
        """FT-02: Missing profile items must be classified as NO_EVIDENCE, not GAP."""
        efua = self.profiles_by_id["SYN-03"]
        assessment = assess_student_profile(efua)
        self.assertLess(assessment["profile_completeness"], 60.0)
        self.assertGreater(len(assessment["unassessed_nace"]), 0)

        recs = recommend_internships(efua, SEED_INTERNSHIPS)
        data_rec = next(r for r in recs if r.internship_id == "INT-002")

        matched_codes = {c.code for c in data_rec.matched_criteria}
        gap_codes = {c.code for c in data_rec.gap_criteria}
        no_ev_codes = {c.code for c in data_rec.no_evidence_criteria}

        self.assertIn("tech_sql_databases", matched_codes)
        self.assertIn("tech_data_analytics", gap_codes)
        self.assertIn("tech_python", no_ev_codes)
        self.assertNotIn("tech_python", gap_codes)

    def test_unavailable_posting_metadata_is_flagged(self) -> None:
        """FT-03: Unavailable GPA or stipend in postings must be reported explicitly."""
        ama = self.profiles_by_id["SYN-01"]
        recs = recommend_internships(ama, SEED_INTERNSHIPS)

        rec_004 = next(r for r in recs if r.internship_id == "INT-004")
        rec_005 = next(r for r in recs if r.internship_id == "INT-005")

        self.assertTrue(
            any(c.code == "meta_min_gpa" and c.status == "UNAVAILABLE" for c in rec_004.unavailable_criteria)
        )
        self.assertTrue(
            any(c.code == "meta_stipend" and c.status == "UNAVAILABLE" for c in rec_005.unavailable_criteria)
        )

    def test_cv_parsing_docx_and_pdf_samples(self) -> None:
        """FT-04: Verify CV upload pipeline extracts academic fields and quoted evidence."""
        kwame_docx = os.path.join(SAMPLES_DIR, "kwame_amankwah_cs.docx")
        with open(kwame_docx, "rb") as fh:
            res = parse_cv_file("kwame_amankwah_cs.docx", fh.read(), today=date(2026, 11, 22))
        prof = res["profile"]
        self.assertEqual(prof["name"], "Kwame Agyeman Amankwah")
        self.assertEqual(prof["program"], "BSc Computer Science")
        self.assertEqual(prof["year_of_study"], 3)
        self.assertAlmostEqual(prof["gpa"], 3.62, places=2)
        self.assertIn("tech_python", prof["competencies"])
        self.assertIn("tech_python", res["evidence"])
        # Mobile dev is not on Kwame's CV -> must remain absent (unassessed), not 1
        self.assertNotIn("tech_mobile_dev", prof["competencies"])

        # Empty / unsupported files raise CVParseError cleanly
        with self.assertRaises(CVParseError):
            parse_cv_file("scan.png", b"not-a-cv")

    def test_ai_ml_model_training_and_prediction(self) -> None:
        """AI-01: Verify scikit-learn ML model bundle loads with strong CV R2 and bounded outputs."""
        bundle = get_ai_model_bundle()
        self.assertGreaterEqual(bundle["n_samples"], 1800)
        best = bundle["best_model_name"]
        self.assertGreater(bundle["metrics"][best]["r2"], 0.90)

        score = predict_ml_fit_score(self.profiles_by_id["SYN-01"], SEED_INTERNSHIPS[0], 0.72)
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 100.0)

    def test_live_feed_normalization_helpers(self) -> None:
        """AI-02: Verify live job feed HTML cleaning, domain inference, and skill extraction."""
        clean = _strip_html("<p>Build <b>Python</b> &amp; SQL microservices with Docker.</p>")
        self.assertEqual(clean, "Build Python & SQL microservices with Docker.")
        self.assertEqual(_infer_domain("Machine Learning Intern", "NLP and PyTorch"), "Artificial Intelligence")
        req, pref, kws = _extract_posting_competencies("Backend Python Intern", clean)
        self.assertIn("tech_python", req)
        self.assertTrue(len(kws) >= 2)

    def test_recommendation_domain_relevance_across_profiles(self) -> None:
        """RT-01 to RT-04: Verify top recommendations align with each synthetic profile's domain."""
        ama_recs = recommend_internships(self.profiles_by_id["SYN-01"], SEED_INTERNSHIPS)
        top3_ama = {r.internship_id for r in ama_recs[:3]}
        self.assertTrue(top3_ama & {"INT-001", "INT-003"})

        kojo_recs = recommend_internships(self.profiles_by_id["SYN-02"], SEED_INTERNSHIPS)
        top3_kojo_domains = {r.domain for r in kojo_recs[:3]}
        self.assertTrue(top3_kojo_domains.issubset({"Web Development", "UI/UX Design"}))

        yaw_recs = recommend_internships(self.profiles_by_id["SYN-04"], SEED_INTERNSHIPS)
        self.assertEqual(yaw_recs[0].internship_id, "INT-011")
        rec_005 = next(r for r in yaw_recs if r.internship_id == "INT-005")
        self.assertEqual(rec_005.eligibility_status, "Ineligible")

        nana_recs = recommend_internships(self.profiles_by_id["SYN-05"], SEED_INTERNSHIPS)
        self.assertIn(nana_recs[0].internship_id, {"INT-009", "INT-013", "INT-032"})

    def test_eligibility_filtering_and_gpa_year_constraints(self) -> None:
        """RT-05: Low-GPA student (SYN-06, GPA 2.40) must be marked Ineligible for GPA >= 2.8 postings."""
        kofi = self.profiles_by_id["SYN-06"]
        recs = recommend_internships(kofi, SEED_INTERNSHIPS)
        eligible_ids = {r.internship_id for r in recs if r.eligibility_status == "Eligible"}
        self.assertIn("INT-004", eligible_ids)
        self.assertIn("INT-014", eligible_ids)

        rec_008 = next(r for r in recs if r.internship_id == "INT-008")
        self.assertEqual(rec_008.eligibility_status, "Ineligible")

        kojo_recs = recommend_internships(self.profiles_by_id["SYN-02"], SEED_INTERNSHIPS)
        rec_001 = next(r for r in kojo_recs if r.internship_id == "INT-001")
        self.assertEqual(rec_001.eligibility_status, "Ineligible")

    def test_auth_signup_login_and_session(self) -> None:
        """FT-05: Verify salted PBKDF2 signup, login, token lookup, and logout."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "auth_test.db")
            init_db(db_path, seed=False)
            res = signup_user("Ama Mensah", "ama@acity.edu.gh", "secret123", "BSc Computer Science", 3, db_path)
            self.assertIn("token", res)
            user = get_user_by_token(res["token"], db_path)
            self.assertIsNotNone(user)
            self.assertEqual(user["email"], "ama@acity.edu.gh")

            login_res = login_user("ama@acity.edu.gh", "secret123", db_path)
            self.assertIn("token", login_res)
            updated = update_user_settings(login_res["token"], "Ama K. Mensah", "BSc Data Science", 4, db_path)
            self.assertEqual(updated["program"], "BSc Data Science")
            change_password(login_res["token"], "newpass456", db_path)
            self.assertIn("token", login_user("ama@acity.edu.gh", "newpass456", db_path))

            g_res = google_signin("kwame.amankwah@acity.edu.gh", "Kwame Amankwah", db_path=db_path)
            self.assertEqual(g_res["user"]["email"], "kwame.amankwah@acity.edu.gh")

            logout_token(login_res["token"], db_path)
            self.assertIsNone(get_user_by_token(login_res["token"], db_path))

    def test_ai_advisor_and_acity_curriculum_mapping(self) -> None:
        """AI-03: Verify AI Advisor surfaces opportunity-expanding skill upgrades & ACity courses."""
        efua = self.profiles_by_id["SYN-03"]
        assessment = assess_student_profile(efua)
        self.assertEqual(len(assessment["technical_breakdown"]), 15)
        recs = recommend_internships(efua, SEED_INTERNSHIPS)
        advice = generate_ai_advice(efua, assessment, recs)
        self.assertEqual(advice["total_opportunities"], 60)
        self.assertGreaterEqual(len(advice["cv_quick_wins"]), 1)
        self.assertGreaterEqual(len(courses_for_competency("tech_web_dev")), 1)

    def test_international_mobility_and_sponsorship_policy(self) -> None:
        """RT-07: Outside Ghana, only Remote or Fully Sponsored on-site roles are Eligible."""
        ama = self.profiles_by_id["SYN-01"]
        unsponsored_overseas = {
            "id": "INT-TEST-OVERSEAS",
            "title": "Unsponsored On-site Software Intern",
            "company": "Foreign Corp",
            "location": "Berlin, Germany",
            "work_mode": "On-site",
            "domain": "Software Engineering",
            "duration": "3 Months",
            "stipend": "EUR 1,000 / month",
            "min_year": 3,
            "min_gpa": 3.0,
            "eligible_programs": ["BSc Computer Science"],
            "description": "Python and SQL software development.",
            "keywords": ["python", "sql"],
            "required_competencies": {"tech_python": 3},
            "preferred_competencies": {},
        }
        recs = recommend_internships(ama, SEED_INTERNSHIPS + [unsponsored_overseas])
        by_id = {r.internship_id: r for r in recs}

        # Global Remote NGO (UNICEF) -> Eligible
        self.assertEqual(by_id["INT-036"].geo_scope, "Global Remote")
        self.assertEqual(by_id["INT-036"].eligibility_status, "Eligible")
        self.assertEqual(by_id["INT-036"].org_type, "International NGO / UN")

        # Global Fully Sponsored Research Lab (CERN) -> Eligible
        self.assertEqual(by_id["INT-038"].geo_scope, "Global Fully Sponsored")
        self.assertEqual(by_id["INT-038"].eligibility_status, "Eligible")
        self.assertEqual(by_id["INT-038"].org_type, "Research Lab")

        # Startup checks: Ghana Startup (Swoove), Global Remote Startup (Pula), Fully Sponsored Startup (Wave)
        self.assertEqual(by_id["INT-046"].org_type, "Startup")
        self.assertEqual(by_id["INT-051"].geo_scope, "Global Remote")
        self.assertEqual(by_id["INT-051"].eligibility_status, "Eligible")
        self.assertEqual(by_id["INT-055"].geo_scope, "Global Fully Sponsored")
        self.assertEqual(by_id["INT-055"].eligibility_status, "Eligible")

        # Unsponsored Overseas On-site -> Ineligible
        self.assertEqual(by_id["INT-TEST-OVERSEAS"].geo_scope, "International (Unsponsored)")
        self.assertEqual(by_id["INT-TEST-OVERSEAS"].eligibility_status, "Ineligible")

    def test_justification_consistency(self) -> None:
        """RT-06: Justification text must accurately reflect computed score and counts."""
        ama = self.profiles_by_id["SYN-01"]
        recs = recommend_internships(ama, SEED_INTERNSHIPS)
        for r in recs:
            self.assertIn(f"{r.overall_score}%", r.justification_summary)
            self.assertIn(r.eligibility_status, r.justification_summary)
            self.assertGreaterEqual(len(r.action_plan), 1)


if __name__ == "__main__":
    unittest.main()
