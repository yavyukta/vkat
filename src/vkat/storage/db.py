"""Database connection and table initialization for SQLite."""

import sqlite3
from pathlib import Path
from typing import Optional

DEFAULT_DB_PATH = Path("vkat.db")


def get_db_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    target_path = db_path or DEFAULT_DB_PATH
    conn = sqlite3.connect(str(target_path))
    conn.row_factory = sqlite3.Row
    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Optional[Path] = None) -> None:
    conn = get_db_connection(db_path)
    with conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS runs (
            id TEXT PRIMARY KEY,
            target_url TEXT NOT NULL,
            created_at TEXT NOT NULL,
            completed_at TEXT,
            status TEXT NOT NULL,
            total_steps INTEGER DEFAULT 0,
            browser TEXT DEFAULT 'chromium',
            issues_count INTEGER DEFAULT 0,
            metadata_json TEXT DEFAULT '{}'
        );

        CREATE TABLE IF NOT EXISTS trace_steps (
            id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL,
            step_number INTEGER NOT NULL,
            key_action TEXT NOT NULL,
            element_fingerprint TEXT NOT NULL,
            tag_name TEXT NOT NULL,
            role TEXT,
            accessible_name TEXT,
            dom_path TEXT,
            bounding_box_json TEXT,
            computed_styles_json TEXT,
            screenshot_path TEXT,
            crop_screenshot_path TEXT,
            unfocused_crop_path TEXT,
            url TEXT,
            is_in_dialog INTEGER DEFAULT 0,
            attributes_json TEXT,
            FOREIGN KEY (run_id) REFERENCES runs (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS issues (
            id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL,
            rule_id TEXT NOT NULL,
            element_fingerprint TEXT NOT NULL,
            element_summary TEXT NOT NULL,
            severity TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            suggested_fix TEXT NOT NULL,
            evidence_json TEXT,
            confidence REAL DEFAULT 1.0,
            status TEXT DEFAULT 'detected',
            FOREIGN KEY (run_id) REFERENCES runs (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS retest_results (
            id TEXT PRIMARY KEY,
            baseline_run_id TEXT NOT NULL,
            retest_run_id TEXT NOT NULL,
            element_fingerprint TEXT NOT NULL,
            rule_id TEXT NOT NULL,
            status TEXT NOT NULL,
            explanation TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (baseline_run_id) REFERENCES runs (id) ON DELETE CASCADE,
            FOREIGN KEY (retest_run_id) REFERENCES runs (id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_traces_run_id ON trace_steps (run_id);
        CREATE INDEX IF NOT EXISTS idx_issues_run_id ON issues (run_id);
        CREATE INDEX IF NOT EXISTS idx_retest_baseline ON retest_results (baseline_run_id);
        """)
    conn.close()
