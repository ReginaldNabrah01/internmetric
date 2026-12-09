"""
Web application server for the AI-Based Employability Assessment and
Internship Recommendation System (Academic City University).

Serves the single-page frontend in static/ and a JSON REST API:

  GET  /api/health                 Service status and PDF backend availability
  GET  /api/taxonomy               Competency taxonomy and proficiency scale
  GET  /api/profiles               Saved / synthetic student profiles
  POST /api/profiles               Save a reviewed profile
  GET  /api/internships            Internship catalogue
  POST /api/internships            Add an internship posting
  GET  /api/cv/samples             List of downloadable synthetic sample CVs
  POST /api/cv/parse               Parse an uploaded CV {filename, content_base64}
  POST /api/cv/sample              Parse a bundled sample CV {id}
  POST /api/assess-and-recommend   Readiness assessment + ranked recommendations
"""

from dataclasses import asdict
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import base64
import binascii
import json
import os
import sys
from typing import Any, Dict
import uuid

from engine.advisor import generate_ai_advice
from engine.ai_model import get_ai_model_bundle
from engine.auth import (
    change_password,
    get_user_by_token,
    google_signin,
    login_user,
    logout_token,
    signup_user,
    update_user_settings,
)
from engine.competencies import NACE_COMPETENCIES, PROFICIENCY_LABELS, TECHNICAL_COMPETENCIES
from engine.cv_parser import MAX_CV_BYTES, PdfReader, CVParseError, parse_cv_file
from engine.live_feeds import fetch_live_internships
from engine.database import (
    DEFAULT_DB_PATH,
    init_db,
    list_internships,
    list_profiles,
    replace_live_internships,
    save_internship,
    save_profile,
)
from engine.matcher import assess_student_profile, recommend_internships

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
SAMPLES_DIR = os.path.join(STATIC_DIR, "samples")
MAX_BODY_BYTES = int(MAX_CV_BYTES * 1.4) + 4096  # base64 overhead

SAMPLE_CVS = [
    {
        "id": "kwame_amankwah_cs",
        "name": "Kwame Agyeman Amankwah",
        "summary": "BSc Computer Science · Level 300 · Backend & ML",
        "file": "kwame_amankwah_cs.pdf",
    },
    {
        "id": "richard_homiah_it",
        "name": "Richard Fiifi Homiah",
        "summary": "BSc Information Technology · Level 200 · Frontend & UI/UX",
        "file": "richard_homiah_it.docx",
    },
    {
        "id": "reginald_nabrah_cs",
        "name": "Reginald Justin Tetteh Nabrah",
        "summary": "BSc Computer Science · Level 300 · Software & Analytics",
        "file": "reginald_nabrah_cs.pdf",
    },
]
SAMPLE_BY_ID = {s["id"]: s for s in SAMPLE_CVS}


class EmployabilityHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def log_message(self, format: str, *args: Any) -> None:
        sys.stderr.write(f"[Server] {self.address_string()} - {format % args}\n")

    def end_headers(self) -> None:
        # Always serve fresh frontend assets during development/demo.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY_BYTES:
            raise ValueError("Request too large. CV files must be 5 MB or smaller.")
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    # ------------------------------------------------------------------ GET
    def do_GET(self) -> None:
        """Route incoming GET requests to REST API endpoints or static frontend files."""
        # Strip any query string so exact route matching works reliably
        path = self.path.split("?", 1)[0]

        # Health check endpoint used by monitoring and cloud hosts (Render/Railway)
        if path == "/api/health":
            self._send_json({
                "status": "ok",
                "service": "InternMetric - AI-Based Employability Assessment and Internship Recommendation System",
                "pdf_backend": "pypdf" if PdfReader is not None else "basic",
            })
            return

        # Return the 19-competency taxonomy (8 NACE + 11 Technical) and 0-4 proficiency labels
        if path == "/api/taxonomy":
            self._send_json({
                "proficiency_labels": PROFICIENCY_LABELS,
                "nace_competencies": [asdict(c) for c in NACE_COMPETENCIES],
                "technical_competencies": [asdict(c) for c in TECHNICAL_COMPETENCIES],
            })
            return

        # Return all stored synthetic and saved student profiles from SQLite
        if path == "/api/profiles":
            self._send_json({"profiles": list_profiles(DEFAULT_DB_PATH)})
            return

        # Return all curated (45) and live-synced internship postings from SQLite
        if path == "/api/internships":
            self._send_json({"internships": list_internships(DEFAULT_DB_PATH)})
            return

        # Return metadata for bundled downloadable sample CVs (PDF/DOCX)
        if path == "/api/cv/samples":
            self._send_json({"samples": [
                {**s, "url": f"/samples/{s['file']}"} for s in SAMPLE_CVS
                if os.path.exists(os.path.join(SAMPLES_DIR, s["file"]))
            ]})
            return

        # Verify Bearer session token and return the currently signed-in student
        if path == "/api/auth/me":
            token = (self.headers.get("Authorization") or "").replace("Bearer ", "").strip()
            user = get_user_by_token(token, DEFAULT_DB_PATH)
            self._send_json({"authenticated": user is not None, "user": user})
            return

        # Return live 5-fold cross-validation metrics and feature importances for the trained ML model
        if path == "/api/ai/status":
            bundle = get_ai_model_bundle()
            self._send_json({
                "best_model_name": bundle["best_model_name"],
                "metrics": bundle["metrics"],
                "feature_importances": bundle["feature_importances"],
                "n_samples": bundle["n_samples"],
                "n_features": bundle["n_features"],
            })
            return

        # Default root route serves the single-page student portal (static/index.html)
        if path == "/":
            self.path = "/index.html"
        super().do_GET()

    # ----------------------------------------------------------------- POST
    def do_POST(self) -> None:
        try:
            data = self._read_json_body()
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=413)
            return
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON payload"}, status=400)
            return

        if self.path == "/api/cv/parse":
            filename = str(data.get("filename") or "cv")
            try:
                raw = base64.b64decode(data.get("content_base64") or "", validate=True)
            except (binascii.Error, ValueError):
                self._send_json({"error": "The file could not be decoded. Please try uploading again."}, status=400)
                return
            self._parse_and_respond(filename, raw)
            return

        if self.path == "/api/cv/sample":
            sample = SAMPLE_BY_ID.get(str(data.get("id")))
            if not sample:
                self._send_json({"error": "Unknown sample CV."}, status=404)
                return
            with open(os.path.join(SAMPLES_DIR, sample["file"]), "rb") as fh:
                self._parse_and_respond(sample["file"], fh.read())
            return

        if self.path == "/api/auth/signup":
            try:
                res = signup_user(
                    full_name=data.get("full_name", ""),
                    email=data.get("email", ""),
                    password=data.get("password", ""),
                    program=data.get("program", "BSc Computer Science"),
                    year_of_study=int(data.get("year_of_study") or 3),
                    db_path=DEFAULT_DB_PATH,
                )
                self._send_json(res, status=201)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/auth/login":
            try:
                res = login_user(
                    email=data.get("email", ""),
                    password=data.get("password", ""),
                    db_path=DEFAULT_DB_PATH,
                )
                self._send_json(res)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=401)
            return

        if self.path == "/api/auth/logout":
            token = (self.headers.get("Authorization") or "").replace("Bearer ", "").strip()
            logout_token(token, DEFAULT_DB_PATH)
            self._send_json({"logged_out": True})
            return

        if self.path == "/api/auth/google":
            try:
                res = google_signin(
                    email=data.get("email", ""),
                    full_name=data.get("full_name", ""),
                    program=data.get("program", "BSc Computer Science"),
                    year_of_study=int(data.get("year_of_study") or 3),
                    db_path=DEFAULT_DB_PATH,
                )
                self._send_json(res)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/auth/settings":
            token = (self.headers.get("Authorization") or "").replace("Bearer ", "").strip()
            try:
                user = update_user_settings(
                    token=token,
                    full_name=data.get("full_name", ""),
                    program=data.get("program", "BSc Computer Science"),
                    year_of_study=int(data.get("year_of_study") or 3),
                    db_path=DEFAULT_DB_PATH,
                )
                self._send_json({"saved": True, "user": user})
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/auth/password":
            token = (self.headers.get("Authorization") or "").replace("Bearer ", "").strip()
            try:
                change_password(
                    token=token,
                    new_password=data.get("new_password", ""),
                    db_path=DEFAULT_DB_PATH,
                )
                self._send_json({"updated": True})
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/assess-and-recommend":
            internships = list_internships(DEFAULT_DB_PATH)
            assessment = assess_student_profile(data)
            recommendations = recommend_internships(data, internships)
            advisor = generate_ai_advice(data, assessment, recommendations)
            self._send_json({
                "assessment": assessment,
                "recommendations": [asdict(r) for r in recommendations],
                "advisor": advisor,
                "total_internships_evaluated": len(internships),
            })
            return

        if self.path == "/api/profiles":
            data["id"] = data.get("id") or f"STU-{uuid.uuid4().hex[:6].upper()}"
            stored = {k: v for k, v in data.items() if k not in ("cv_text", "contact")}  # data minimisation
            save_profile(stored, DEFAULT_DB_PATH)
            self._send_json({"saved": True, "profile": stored}, status=201)
            return

        if self.path == "/api/internships/sync-live":
            live_res = fetch_live_internships(limit=30)
            saved_count = replace_live_internships(live_res["internships"], DEFAULT_DB_PATH)
            self._send_json({
                "synced": saved_count,
                "sources_ok": live_res["sources_ok"],
                "errors": live_res["errors"],
                "fetched_at": live_res["fetched_at"],
                "total_internships": len(list_internships(DEFAULT_DB_PATH)),
            })
            return

        if self.path == "/api/internships":
            if not data.get("title") or not data.get("company"):
                self._send_json({"error": "Title and company are required."}, status=400)
                return
            data["id"] = data.get("id") or f"INT-{uuid.uuid4().hex[:6].upper()}"
            save_internship(data, DEFAULT_DB_PATH)
            self._send_json({"saved": True, "internship": data}, status=201)
            return

        self._send_json({"error": "Endpoint not found"}, status=404)

    def _parse_and_respond(self, filename: str, raw: bytes) -> None:
        try:
            result = parse_cv_file(filename, raw)
        except CVParseError as exc:
            self._send_json({"error": str(exc)}, status=422)
            return
        except Exception:
            self._send_json({"error": "Something went wrong while reading this CV. Please try a PDF or DOCX file."}, status=500)
            return
        self._send_json(result)


def _bg_sync_live() -> None:
    try:
        live_res = fetch_live_internships(limit=30)
        if live_res["internships"]:
            replace_live_internships(live_res["internships"], DEFAULT_DB_PATH)
    except Exception:
        pass


def run_server(host: str = "127.0.0.1", port: int = 8050) -> None:
    """Initialize SQLite storage and start the multi-threaded HTTP server."""
    import threading
    init_db(DEFAULT_DB_PATH, seed=True)
    # Pre-warm ML model and sync live open postings in background so startup stays instant
    threading.Thread(target=get_ai_model_bundle, daemon=True).start()
    threading.Thread(target=_bg_sync_live, daemon=True).start()
    server = ThreadingHTTPServer((host, port), EmployabilityHandler)
    print(f"InternMetric running at http://{host}:{port}")
    if PdfReader is None:
        print("WARNING: 'pypdf' is not installed; PDF CVs will use a basic extractor. "
              "Run with .venv\\Scripts\\python app.py or install requirements.txt.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()


if __name__ == "__main__":
    # Read HOST and PORT from environment variables so cloud platforms (Render/Railway) bind 0.0.0.0:$PORT
    bind_host = os.environ.get("HOST", "127.0.0.1")
    bind_port = int(os.environ.get("PORT", "8050"))
    run_server(host=bind_host, port=bind_port)
