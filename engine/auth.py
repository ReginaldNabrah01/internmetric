"""
Authentication & Session Management for InternMetric (Academic City University).

Uses standard-library salted PBKDF2-HMAC-SHA256 password hashing and
cryptographically secure session tokens stored in SQLite.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from engine.database import DEFAULT_DB_PATH, get_connection

_ITERATIONS = 120_000


def _hash_password(password: str, salt: Optional[bytes] = None) -> str:
    salt_bytes = salt or os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, _ITERATIONS)
    return f"{salt_bytes.hex()}${dk.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, dk_hex = stored_hash.split("$", 1)
        candidate = _hash_password(password, bytes.fromhex(salt_hex))
        return hmac.compare_digest(candidate, stored_hash)
    except Exception:
        return False


def signup_user(
    full_name: str,
    email: str,
    password: str,
    program: str = "BSc Computer Science",
    year_of_study: int = 3,
    db_path: str = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    email_norm = (email or "").strip().lower()
    name_clean = (full_name or "").strip()
    if not name_clean or len(name_clean) < 2:
        raise ValueError("Please enter your full name.")
    if "@" not in email_norm or "." not in email_norm.split("@")[-1]:
        raise ValueError("Please enter a valid university or personal email address.")
    if not password or len(password) < 6:
        raise ValueError("Password must be at least 6 characters long.")

    conn = get_connection(db_path)
    try:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email_norm,)).fetchone()
        if existing:
            raise ValueError("An account with this email already exists. Please sign in instead.")

        user_id = f"USR-{secrets.token_hex(4).upper()}"
        pw_hash = _hash_password(password)
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            """
            INSERT INTO users (id, full_name, email, password_hash, program, year_of_study, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, name_clean, email_norm, pw_hash, program, int(year_of_study or 3), now),
        )
        token = secrets.token_urlsafe(32)
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)",
            (token, user_id, now),
        )
        conn.commit()
        return {
            "token": token,
            "user": {
                "id": user_id,
                "full_name": name_clean,
                "email": email_norm,
                "program": program,
                "year_of_study": int(year_of_study or 3),
            },
        }
    finally:
        conn.close()


def login_user(email: str, password: str, db_path: str = DEFAULT_DB_PATH) -> Dict[str, Any]:
    email_norm = (email or "").strip().lower()
    if not email_norm or not password:
        raise ValueError("Please enter both your email and password.")

    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email_norm,)).fetchone()
        if not row or not _verify_password(password, row["password_hash"]):
            raise ValueError("Invalid email or password.")

        token = secrets.token_urlsafe(32)
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)",
            (token, row["id"], now),
        )
        conn.commit()
        return {
            "token": token,
            "user": {
                "id": row["id"],
                "full_name": row["full_name"],
                "email": row["email"],
                "program": row["program"],
                "year_of_study": row["year_of_study"],
            },
        }
    finally:
        conn.close()


def get_user_by_token(token: str, db_path: str = DEFAULT_DB_PATH) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            """
            SELECT u.id, u.full_name, u.email, u.program, u.year_of_study
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ?
            """,
            (token,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def logout_token(token: str, db_path: str = DEFAULT_DB_PATH) -> None:
    if not token:
        return
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
    finally:
        conn.close()


def google_signin(
    email: str,
    full_name: str = "",
    program: str = "BSc Computer Science",
    year_of_study: int = 3,
    db_path: str = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    """Sign in or auto-provision a student account via Google Sign-In."""
    email_norm = (email or "").strip().lower()
    if "@" not in email_norm or "." not in email_norm.split("@")[-1]:
        raise ValueError("Please enter a valid Google or @acity.edu.gh email address.")

    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email_norm,)).fetchone()
        now = datetime.now(timezone.utc).isoformat()
        if row:
            user_id = row["id"]
            user_obj = {
                "id": row["id"],
                "full_name": row["full_name"],
                "email": row["email"],
                "program": row["program"],
                "year_of_study": row["year_of_study"],
            }
        else:
            inferred_name = (full_name or "").strip() or email_norm.split("@")[0].replace(".", " ").replace("_", " ").title()
            user_id = f"USR-{secrets.token_hex(4).upper()}"
            pw_hash = _hash_password(secrets.token_urlsafe(24))
            conn.execute(
                """
                INSERT INTO users (id, full_name, email, password_hash, program, year_of_study, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (user_id, inferred_name, email_norm, pw_hash, program, int(year_of_study or 3), now),
            )
            user_obj = {
                "id": user_id,
                "full_name": inferred_name,
                "email": email_norm,
                "program": program,
                "year_of_study": int(year_of_study or 3),
            }

        token = secrets.token_urlsafe(32)
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)",
            (token, user_id, now),
        )
        conn.commit()
        return {"token": token, "user": user_obj}
    finally:
        conn.close()


def update_user_settings(
    token: str,
    full_name: str,
    program: str,
    year_of_study: int,
    db_path: str = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    user = get_user_by_token(token, db_path)
    if not user:
        raise ValueError("You must be signed in to update account settings.")
    name_clean = (full_name or "").strip()
    if len(name_clean) < 2:
        raise ValueError("Full name must be at least 2 characters.")

    conn = get_connection(db_path)
    try:
        conn.execute(
            "UPDATE users SET full_name = ?, program = ?, year_of_study = ? WHERE id = ?",
            (name_clean, program, int(year_of_study or 3), user["id"]),
        )
        conn.commit()
        return {
            "id": user["id"],
            "full_name": name_clean,
            "email": user["email"],
            "program": program,
            "year_of_study": int(year_of_study or 3),
        }
    finally:
        conn.close()


def change_password(
    token: str,
    new_password: str,
    db_path: str = DEFAULT_DB_PATH,
) -> None:
    user = get_user_by_token(token, db_path)
    if not user:
        raise ValueError("You must be signed in to change your password.")
    if not new_password or len(new_password) < 6:
        raise ValueError("New password must be at least 6 characters long.")
    conn = get_connection(db_path)
    try:
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (_hash_password(new_password), user["id"]),
        )
        conn.commit()
    finally:
        conn.close()
