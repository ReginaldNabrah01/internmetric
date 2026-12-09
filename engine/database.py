"""
SQLite persistence layer for student profiles and internship postings.
"""

import json
import os
import sqlite3
from typing import Any, Dict, List, Optional

from engine.seed_data import SEED_INTERNSHIPS, SYNTHETIC_PROFILES

DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "employability.db",
)


def get_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DEFAULT_DB_PATH, seed: bool = True) -> None:
    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS internships (
                id TEXT PRIMARY KEY,
                payload TEXT NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS student_profiles (
                id TEXT PRIMARY KEY,
                payload TEXT NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                program TEXT NOT NULL,
                year_of_study INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()

        if seed:
            # Always INSERT OR REPLACE curated seed postings so verified URLs/metadata auto-sync into existing DBs
            for item in SEED_INTERNSHIPS:
                cur.execute(
                    "INSERT OR REPLACE INTO internships (id, payload) VALUES (?, ?)",
                    (item["id"], json.dumps(item)),
                )
            for prof in SYNTHETIC_PROFILES:
                cur.execute(
                    "INSERT OR IGNORE INTO student_profiles (id, payload) VALUES (?, ?)",
                    (prof["id"], json.dumps(prof)),
                )
            conn.commit()
    finally:
        conn.close()


def list_internships(db_path: str = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute("SELECT payload FROM internships ORDER BY id").fetchall()
        return [json.loads(r["payload"]) for r in rows]
    finally:
        conn.close()


def save_internship(internship: Dict[str, Any], db_path: str = DEFAULT_DB_PATH) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            "INSERT OR REPLACE INTO internships (id, payload) VALUES (?, ?)",
            (internship["id"], json.dumps(internship)),
        )
        conn.commit()
    finally:
        conn.close()


def replace_live_internships(items: List[Dict[str, Any]], db_path: str = DEFAULT_DB_PATH) -> int:
    """Replace stale LIVE-* postings with freshly verified live API postings."""
    if not items:
        return 0
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM internships WHERE id LIKE 'LIVE-%'")
        for item in items:
            conn.execute(
                "INSERT OR REPLACE INTO internships (id, payload) VALUES (?, ?)",
                (item["id"], json.dumps(item)),
            )
        conn.commit()
        return len(items)
    finally:
        conn.close()


def list_profiles(db_path: str = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute("SELECT payload FROM student_profiles ORDER BY id").fetchall()
        return [json.loads(r["payload"]) for r in rows]
    finally:
        conn.close()


def get_profile(profile_id: str, db_path: str = DEFAULT_DB_PATH) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT payload FROM student_profiles WHERE id = ?", (profile_id,)
        ).fetchone()
        return json.loads(row["payload"]) if row else None
    finally:
        conn.close()


def save_profile(profile: Dict[str, Any], db_path: str = DEFAULT_DB_PATH) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            "INSERT OR REPLACE INTO student_profiles (id, payload) VALUES (?, ?)",
            (profile["id"], json.dumps(profile)),
        )
        conn.commit()
    finally:
        conn.close()
