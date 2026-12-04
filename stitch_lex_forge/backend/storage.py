"""SQLite persistence initialization, corpus storage, and matter storage for LexForge."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Optional

from .config import settings
from .schemas import DatabaseStatus


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS matters (
    id TEXT PRIMARY KEY,
    feature_name TEXT NOT NULL,
    feature_description TEXT NOT NULL,
    jurisdictions_json TEXT NOT NULL,
    frameworks_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    corpus_verified INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS analysis_artifacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    matter_id TEXT NOT NULL,
    artifact_type TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    corpus_verified INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (matter_id) REFERENCES matters(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS amendment_simulations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    matter_id TEXT NOT NULL,
    clause_text TEXT NOT NULL,
    result_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (matter_id) REFERENCES matters(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS corpus_documents (
    document_id TEXT PRIMARY KEY,
    document_name TEXT NOT NULL,
    framework_id TEXT NOT NULL,
    jurisdiction_id TEXT NOT NULL,
    source_citation TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_path TEXT,
    sha256 TEXT NOT NULL,
    page_count INTEGER,
    sections_count INTEGER NOT NULL DEFAULT 0,
    ingested_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS corpus_sections (
    section_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    document_name TEXT NOT NULL,
    framework_id TEXT NOT NULL,
    jurisdiction_id TEXT NOT NULL,
    section_number TEXT NOT NULL,
    section_title TEXT NOT NULL,
    exact_text TEXT NOT NULL,
    page_number INTEGER,
    source_citation TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    section_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (document_id) REFERENCES corpus_documents(document_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_corpus_sections_doc ON corpus_sections(document_id);
CREATE INDEX IF NOT EXISTS idx_corpus_sections_jur_fw ON corpus_sections(jurisdiction_id, framework_id);
CREATE INDEX IF NOT EXISTS idx_artifacts_matter ON analysis_artifacts(matter_id, artifact_type);
"""


class StorageError(RuntimeError):
    """Raised when SQLite initialization or query execution fails."""


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    target = db_path or settings.db_path
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=10.0)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        yield conn
        conn.commit()
    except sqlite3.Error as exc:
        conn.rollback()
        raise StorageError(f"SQLite error: {exc}") from exc
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> DatabaseStatus:
    """Create SQLite database file and required tables if they do not exist."""
    target = db_path or settings.db_path
    try:
        with get_connection(target) as conn:
            conn.executescript(SCHEMA_SQL)
            row = conn.execute("SELECT COUNT(*) AS cnt FROM matters;").fetchone()
            count = int(row["cnt"]) if row else 0
        return DatabaseStatus(status="ok", path=str(target), matters_count=count)
    except Exception as exc:  # noqa: BLE001
        return DatabaseStatus(
            status="error",
            path=str(target),
            matters_count=0,
            error=str(exc),
        )


def check_db_health(db_path: Path | None = None) -> DatabaseStatus:
    """Verify SQLite connectivity and return matter counts."""
    target = db_path or settings.db_path
    try:
        with get_connection(target) as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM matters;").fetchone()
            count = int(row["cnt"]) if row else 0
        return DatabaseStatus(status="ok", path=str(target), matters_count=count)
    except Exception as exc:  # noqa: BLE001
        return DatabaseStatus(
            status="error",
            path=str(target),
            matters_count=0,
            error=str(exc),
        )


def upsert_corpus_document(
    document: Dict[str, Any],
    sections: Iterable[Dict[str, Any]],
    db_path: Path | None = None,
) -> None:
    """Store a statutory source document and its extracted sections idempotently."""
    section_list = list(sections)
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.execute(
            """
            INSERT INTO corpus_documents (
                document_id, document_name, framework_id, jurisdiction_id,
                source_citation, file_type, file_path, sha256,
                page_count, sections_count, ingested_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(document_id) DO UPDATE SET
                document_name = excluded.document_name,
                framework_id = excluded.framework_id,
                jurisdiction_id = excluded.jurisdiction_id,
                source_citation = excluded.source_citation,
                file_type = excluded.file_type,
                file_path = excluded.file_path,
                sha256 = excluded.sha256,
                page_count = excluded.page_count,
                sections_count = excluded.sections_count,
                ingested_at = excluded.ingested_at;
            """,
            (
                document["document_id"],
                document["document_name"],
                document["framework_id"],
                document["jurisdiction_id"],
                document["source_citation"],
                document["file_type"],
                document.get("file_path"),
                document["sha256"],
                document.get("page_count"),
                len(section_list),
                document["ingested_at"],
            ),
        )

        conn.execute(
            "DELETE FROM corpus_sections WHERE document_id = ?;",
            (document["document_id"],),
        )

        conn.executemany(
            """
            INSERT INTO corpus_sections (
                section_id, document_id, document_name, framework_id,
                jurisdiction_id, section_number, section_title, exact_text,
                page_number, source_citation, sha256, section_order
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            [
                (
                    sec["section_id"],
                    document["document_id"],
                    sec["document_name"],
                    sec["framework_id"],
                    sec["jurisdiction_id"],
                    sec["section_number"],
                    sec.get("section_title", ""),
                    sec["exact_text"],
                    sec.get("page_number"),
                    sec["source_citation"],
                    sec["sha256"],
                    idx,
                )
                for idx, sec in enumerate(section_list)
            ],
        )


def list_corpus_documents(db_path: Path | None = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        rows = conn.execute(
            """
            SELECT document_id, document_name, framework_id, jurisdiction_id,
                   source_citation, file_type, file_path, sha256,
                   page_count, sections_count, ingested_at
            FROM corpus_documents
            ORDER BY ingested_at DESC, document_name ASC;
            """
        ).fetchall()
        return [dict(row) for row in rows]


def list_corpus_sections(db_path: Path | None = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        rows = conn.execute(
            """
            SELECT section_id, document_id, document_name, framework_id,
                   jurisdiction_id, section_number, section_title, exact_text,
                   page_number, source_citation, sha256, section_order
            FROM corpus_sections
            ORDER BY document_id ASC, section_order ASC;
            """
        ).fetchall()
        return [dict(row) for row in rows]


def get_corpus_section(section_id: str, db_path: Path | None = None) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        row = conn.execute(
            """
            SELECT section_id, document_id, document_name, framework_id,
                   jurisdiction_id, section_number, section_title, exact_text,
                   page_number, source_citation, sha256, section_order
            FROM corpus_sections
            WHERE section_id = ?;
            """,
            (section_id,),
        ).fetchone()
        return dict(row) if row else None


def save_analysis_bundle(
    *,
    matter_id: str,
    feature_name: str,
    feature_description: str,
    jurisdictions: List[str],
    frameworks: List[str],
    status_label: str,
    corpus_checked: bool,
    bundle_dict: Dict[str, Any],
    created_at: str,
    updated_at: str,
    db_path: Path | None = None,
) -> None:
    """Persist a completed analysis bundle into matters + analysis_artifacts."""
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.execute(
            """
            INSERT INTO matters (
                id, feature_name, feature_description, jurisdictions_json,
                frameworks_json, status, corpus_verified, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                feature_name = excluded.feature_name,
                feature_description = excluded.feature_description,
                jurisdictions_json = excluded.jurisdictions_json,
                frameworks_json = excluded.frameworks_json,
                status = excluded.status,
                corpus_verified = excluded.corpus_verified,
                updated_at = excluded.updated_at;
            """,
            (
                matter_id,
                feature_name,
                feature_description,
                json.dumps(jurisdictions),
                json.dumps(frameworks),
                status_label,
                1 if corpus_checked else 0,
                created_at,
                updated_at,
            ),
        )

        conn.execute(
            "DELETE FROM analysis_artifacts WHERE matter_id = ? AND artifact_type = 'bundle';",
            (matter_id,),
        )
        conn.execute(
            """
            INSERT INTO analysis_artifacts (
                matter_id, artifact_type, payload_json, corpus_verified, created_at
            ) VALUES (?, 'bundle', ?, ?, ?);
            """,
            (
                matter_id,
                json.dumps(bundle_dict),
                1 if corpus_checked else 0,
                updated_at,
            ),
        )


def list_matter_bundles(db_path: Path | None = None) -> List[Dict[str, Any]]:
    """Load all persisted analysis bundles ordered newest first."""
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        rows = conn.execute(
            """
            SELECT m.id AS matter_id, m.updated_at, a.payload_json
            FROM matters m
            JOIN analysis_artifacts a ON a.matter_id = m.id
            WHERE a.artifact_type = 'bundle'
            ORDER BY m.updated_at DESC, m.created_at DESC;
            """
        ).fetchall()
        bundles: List[Dict[str, Any]] = []
        for row in rows:
            bundles.append(json.loads(row["payload_json"]))
        return bundles


def get_matter_bundle(matter_id: str, db_path: Path | None = None) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        row = conn.execute(
            """
            SELECT payload_json
            FROM analysis_artifacts
            WHERE matter_id = ? AND artifact_type = 'bundle'
            ORDER BY id DESC
            LIMIT 1;
            """,
            (matter_id,),
        ).fetchone()
        if not row:
            return None
        return json.loads(row["payload_json"])


def save_amendment_simulation(
    *,
    matter_id: str,
    clause_text: str,
    result_dict: Dict[str, Any],
    created_at: str,
    db_path: Path | None = None,
) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.execute(
            """
            INSERT INTO amendment_simulations (
                matter_id, clause_text, result_json, created_at
            ) VALUES (?, ?, ?, ?);
            """,
            (matter_id, clause_text, json.dumps(result_dict), created_at),
        )
