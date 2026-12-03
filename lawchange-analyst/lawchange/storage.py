import hashlib
import sqlite3
from datetime import datetime, timezone
from typing import Any

from lawchange.config import db_path

def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(db_path(), timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db() -> None:
    with _connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            document_key TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            jurisdiction TEXT NOT NULL DEFAULT 'India',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_key TEXT NOT NULL,
            version_number INTEGER NOT NULL,
            content TEXT NOT NULL,
            source_url TEXT NOT NULL,
            source_type TEXT NOT NULL,
            retrieved_at TEXT NOT NULL,
            sha256 TEXT NOT NULL,
            FOREIGN KEY(document_key) REFERENCES documents(document_key),
            UNIQUE(document_key, version_number)
        );
        CREATE INDEX IF NOT EXISTS idx_versions_document_key
          ON versions(document_key, version_number);
        """)
init_db()

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def add_version(
    title: str,
    content: str,
    source_url: str,
    source_type: str = "uploaded",
    document_key: str | None = None,
    jurisdiction: str = "India",
) -> dict[str, Any]:
    title = title.strip()
    content = content.strip()
    if not title:
        raise ValueError("Title cannot be empty.")
    if not content:
        raise ValueError("Document content cannot be empty.")
    if not source_url.strip():
        raise ValueError("A source URL or source description is required.")
    key = (document_key or title.lower().strip()).strip().replace(" ", "-")
    if not key:
        raise ValueError("Document key cannot be empty.")

    with _connect() as conn:
        existing = conn.execute(
            "SELECT document_key FROM documents WHERE document_key = ?", (key,)
        ).fetchone()
        if existing is None:
            conn.execute(
                "INSERT INTO documents(document_key,title,jurisdiction,created_at) VALUES(?,?,?,?)",
                (key, title, jurisdiction, _now()),
            )
        else:
            conn.execute(
                "UPDATE documents SET title = ?, jurisdiction = ? WHERE document_key = ?",
                (title, jurisdiction, key),
            )
        row = conn.execute(
            "SELECT COALESCE(MAX(version_number), 0) AS n FROM versions WHERE document_key = ?",
            (key,),
        ).fetchone()
        version_number = int(row["n"]) + 1
        cursor = conn.execute(
            """INSERT INTO versions
            (document_key,version_number,content,source_url,source_type,retrieved_at,sha256)
            VALUES(?,?,?,?,?,?,?)""",
            (key, version_number, content, source_url.strip(), source_type, _now(), _hash(content)),
        )
        version_id = cursor.lastrowid
        result = conn.execute(
            """SELECT v.id, v.document_key, d.title, d.jurisdiction,
                      v.version_number, v.source_url, v.source_type,
                      v.retrieved_at, v.sha256, length(v.content) AS character_count
               FROM versions v JOIN documents d USING(document_key) WHERE v.id = ?""",
            (version_id,),
        ).fetchone()
        return dict(result)

def list_versions(limit: int = 100) -> list[dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute(
            """SELECT v.id, v.document_key, d.title, d.jurisdiction,
                      v.version_number, v.source_url, v.source_type,
                      v.retrieved_at, v.sha256, length(v.content) AS character_count
               FROM versions v JOIN documents d USING(document_key)
               ORDER BY v.id DESC LIMIT ?""",
            (max(1, min(int(limit), 500)),),
        ).fetchall()
        return [dict(r) for r in rows]

def get_version(version_id: int) -> dict[str, Any] | None:
    with _connect() as conn:
        row = conn.execute(
            """SELECT v.*, d.title, d.jurisdiction
               FROM versions v JOIN documents d USING(document_key) WHERE v.id = ?""",
            (version_id,),
        ).fetchone()
        return dict(row) if row else None

def search_documents(keyword: str, limit: int = 50) -> list[dict[str, Any]]:
    keyword = keyword.strip()
    if not keyword:
        return []
    pattern = f"%{keyword}%"
    with _connect() as conn:
        rows = conn.execute(
            """SELECT v.id, v.document_key, d.title, d.jurisdiction,
                      v.version_number, v.source_url, v.source_type,
                      v.retrieved_at, v.sha256, length(v.content) AS character_count
               FROM versions v JOIN documents d USING(document_key)
               WHERE d.title LIKE ? OR v.content LIKE ?
               ORDER BY v.id DESC LIMIT ?""",
            (pattern, pattern, max(1, min(int(limit), 500))),
        ).fetchall()
        return [dict(r) for r in rows]

def compare_versions(old_id: int, new_id: int) -> dict[str, Any]:
    old = get_version(old_id)
    new = get_version(new_id)
    if old is None:
        raise ValueError(f"Version ID {old_id} was not found.")
    if new is None:
        raise ValueError(f"Version ID {new_id} was not found.")
    import difflib
    diff = list(difflib.unified_diff(
        old["content"].splitlines(),
        new["content"].splitlines(),
        fromfile=f'version-{old_id}',
        tofile=f'version-{new_id}',
        lineterm="",
    ))
    return {
        "old": {k: old[k] for k in ("id", "document_key", "title", "version_number", "source_url", "source_type", "retrieved_at", "sha256")},
        "new": {k: new[k] for k in ("id", "document_key", "title", "version_number", "source_url", "source_type", "retrieved_at", "sha256")},
        "same_document": old["document_key"] == new["document_key"],
        "diff": diff,
        "changed": bool(diff),
        "notice": "Text comparison only; this does not establish legal effect or commencement.",
    }
