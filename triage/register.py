"""SQLite register of every saved assessment, plus the reporting queries.

Two tables: use_cases (one row per submission) and findings (one row per rule triggered).
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Iterator

from .models import Result

SCHEMA = """
CREATE TABLE IF NOT EXISTS use_cases (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    date         TEXT NOT NULL,
    title        TEXT NOT NULL,
    description  TEXT,
    team         TEXT,
    submitter    TEXT,
    domain       TEXT,
    rating       TEXT NOT NULL,
    ai_act_tier  TEXT,
    decision     TEXT
);
CREATE TABLE IF NOT EXISTS findings (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    use_case_id  INTEGER NOT NULL REFERENCES use_cases(id) ON DELETE CASCADE,
    rating       TEXT NOT NULL,
    title        TEXT NOT NULL,
    source       TEXT NOT NULL,
    reason       TEXT
);
"""


@contextmanager
def connect(path: str | Path = "register.db") -> Iterator[sqlite3.Connection]:
    """Open the register (creating it if needed), commit on success, always close."""
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def save(conn: sqlite3.Connection, result: Result) -> int:
    uc = result.use_case
    cur = conn.execute(
        "INSERT INTO use_cases (date, title, description, team, submitter, domain, rating, ai_act_tier, decision) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            date.today().isoformat(),
            uc.title,
            uc.description,
            uc.team or "Unassigned",
            uc.submitter,
            uc.domain,
            result.rating.name,
            result.ai_act_tier,
            result.decision,
        ),
    )
    use_case_id = cur.lastrowid
    conn.executemany(
        "INSERT INTO findings (use_case_id, rating, title, source, reason) VALUES (?, ?, ?, ?, ?)",
        [(use_case_id, f.rating.name, f.title, f.source, f.reason) for f in result.findings],
    )
    conn.commit()
    return use_case_id


def list_use_cases(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT id, date, title, team, rating, ai_act_tier FROM use_cases ORDER BY id DESC"
    ).fetchall()


def summary(conn: sqlite3.Connection) -> dict[str, list[sqlite3.Row]]:
    by_rating = conn.execute(
        "SELECT rating, COUNT(*) AS total FROM use_cases GROUP BY rating"
    ).fetchall()
    by_team = conn.execute(
        """
        SELECT team,
               COUNT(*) AS total,
               SUM(rating = 'RED')   AS red,
               SUM(rating = 'AMBER') AS amber,
               SUM(rating = 'GREEN') AS green
        FROM use_cases
        GROUP BY team
        ORDER BY red DESC, amber DESC
        """
    ).fetchall()
    top_findings = conn.execute(
        """
        SELECT source, title, COUNT(DISTINCT use_case_id) AS use_cases
        FROM findings
        GROUP BY source, title
        ORDER BY use_cases DESC, source, title
        LIMIT 10
        """
    ).fetchall()
    return {"by_rating": by_rating, "by_team": by_team, "top_findings": top_findings}
