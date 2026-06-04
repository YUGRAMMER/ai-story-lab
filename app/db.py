import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DB_PATH = Path(__file__).resolve().parent.parent / "ai_story_lab.sqlite3"

SCHEMA = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS characters (
  character_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  sheet_json TEXT NOT NULL,
  created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS sessions (
  session_id TEXT PRIMARY KEY,
  character_id TEXT NOT NULL,
  created_at TEXT DEFAULT (datetime('now')),
  FOREIGN KEY(character_id) REFERENCES characters(character_id)
);

CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT NOT NULL,
  role TEXT NOT NULL, -- 'user' or 'assistant'
  content TEXT NOT NULL,
  created_at TEXT DEFAULT (datetime('now')),
  FOREIGN KEY(session_id) REFERENCES sessions(session_id)
);

CREATE TABLE IF NOT EXISTS memory_chunks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT NOT NULL,
  chunk_type TEXT NOT NULL, -- 'summary' or 'event'
  content TEXT NOT NULL,
  created_at TEXT DEFAULT (datetime('now')),
  FOREIGN KEY(session_id) REFERENCES sessions(session_id)
);
"""

def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()

def upsert_character(character_id: str, name: str, sheet_json: str) -> None:
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO characters(character_id,name,sheet_json) VALUES(?,?,?) "
            "ON CONFLICT(character_id) DO UPDATE SET name=excluded.name, sheet_json=excluded.sheet_json",
            (character_id, name, sheet_json),
        )
        conn.commit()
    finally:
        conn.close()

def get_character(character_id: str) -> Optional[Dict[str, Any]]:
    conn = connect()
    try:
        row = conn.execute("SELECT * FROM characters WHERE character_id=?", (character_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def create_session(session_id: str, character_id: str) -> None:
    conn = connect()
    try:
        conn.execute("INSERT INTO sessions(session_id,character_id) VALUES(?,?)", (session_id, character_id))
        conn.commit()
    finally:
        conn.close()

def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    conn = connect()
    try:
        row = conn.execute("SELECT * FROM sessions WHERE session_id=?", (session_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def add_message(session_id: str, role: str, content: str) -> None:
    conn = connect()
    try:
        conn.execute("INSERT INTO messages(session_id,role,content) VALUES(?,?,?)", (session_id, role, content))
        conn.commit()
    finally:
        conn.close()

def fetch_messages(session_id: str, limit: int = 30) -> List[Dict[str, Any]]:
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT role, content, created_at FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?",
            (session_id, limit),
        ).fetchall()
        rows = list(reversed(rows))
        return [dict(r) for r in rows]
    finally:
        conn.close()

def add_memory_chunk(session_id: str, chunk_type: str, content: str) -> None:
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO memory_chunks(session_id,chunk_type,content) VALUES(?,?,?)",
            (session_id, chunk_type, content),
        )
        conn.commit()
    finally:
        conn.close()

def fetch_memory_chunks(session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT chunk_type, content, created_at FROM memory_chunks WHERE session_id=? ORDER BY id DESC LIMIT ?",
            (session_id, limit),
        ).fetchall()
        rows = list(reversed(rows))
        return [dict(r) for r in rows]
    finally:
        conn.close()