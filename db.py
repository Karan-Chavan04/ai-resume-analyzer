import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "resume_analyses.db"

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resume_text TEXT NOT NULL,
                target_role TEXT NOT NULL,
                response_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )    

def save_analysis(target_role: str, resume_text: str, response_json: str) -> int:
    created_at= datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            """
INSERT INTO analyses (target_role, resume_text, response_json,created_at)
VALUES (?,?,?,?)
""",
(target_role, resume_text, response_json, created_at),
        )
        return int(cursor.lastrowid)

def list_analysis(limit: int=20) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
SELECT id, target_role, created_at
FROM analyses
ORDER BY id DESC
LIMIT ?
""", 
(limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    
def get_analysis(analysis_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, target_role, resume_text, response_json, created_at
            FROM analyses
            WHERE id = ?
""" , 
(analysis_id,),
        ).fetchone()
        return dict(row) if row else None