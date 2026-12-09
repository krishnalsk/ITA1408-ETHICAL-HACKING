"""Secure SQLite scan history storage using parameterized queries and SHA-256 content hashes."""

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "scan_history.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            filename TEXT NOT NULL,
            doc_sha256 TEXT NOT NULL,
            word_count INTEGER NOT NULL,
            sentence_count INTEGER NOT NULL,
            label TEXT NOT NULL,
            ai_probability REAL NOT NULL,
            confidence REAL NOT NULL,
            preview TEXT NOT NULL,
            result_json TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def hash_document(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def save_scan(result: Dict[str, Any], text: str, filename: str = "Direct Text Input", db_path: Path = DB_PATH) -> int:
    conn = get_connection(db_path)
    try:
        preview = " ".join(text.split())[:140]
        cur = conn.execute(
            """
            INSERT INTO scan_history (
                created_at, filename, doc_sha256, word_count, sentence_count,
                label, ai_probability, confidence, preview, result_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                filename,
                hash_document(text),
                int(result["stylometry"]["word_count"]),
                int(result["stylometry"]["sentence_count"]),
                str(result["label"]),
                float(result["ai_probability"]),
                float(result["confidence"]),
                preview,
                json.dumps(result),
            ),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def list_scans(limit: int = 50, db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT id, created_at, filename, doc_sha256, word_count, sentence_count, label, ai_probability, confidence, preview FROM scan_history ORDER BY id DESC LIMIT ?",
            (int(limit),),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_scan_by_id(scan_id: int, db_path: Path = DB_PATH) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM scan_history WHERE id = ?", (int(scan_id),)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def delete_scan(scan_id: int, db_path: Path = DB_PATH) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM scan_history WHERE id = ?", (int(scan_id),))
        conn.commit()
    finally:
        conn.close()
