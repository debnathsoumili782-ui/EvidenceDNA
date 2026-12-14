import json
import sqlite3

from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing


# DATABASE LOCATION

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

DB_PATH = DATA_DIR / "evidencedna.db"


# DATABASE CONNECTION

def get_connection():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# CREATE DATABASE TABLE

def initialize_database():

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS investigations (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    claim TEXT NOT NULL,

                    claim_hash TEXT NOT NULL,

                    word_count INTEGER NOT NULL,

                    character_count INTEGER NOT NULL,

                    status TEXT NOT NULL,

                    created_at TEXT NOT NULL

                )
            """)


# SAVE INVESTIGATION

def save_investigation(
        claim,
        claim_hash,
        word_count,
        character_count,
        status
):

    created_at = datetime.now(timezone.utc).isoformat()

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute("""

                INSERT INTO investigations (

                    claim,
                    claim_hash,
                    word_count,
                    character_count,
                    status,
                    created_at

                )

                VALUES (?, ?, ?, ?, ?, ?)

            """, (

                claim,
                claim_hash,
                word_count,
                character_count,
                status,
                created_at

            ))

            investigation_id = cursor.lastrowid

    return investigation_id


# RETRIEVE INVESTIGATION HISTORY


def get_investigations():

    with closing(get_connection()) as connection:

        rows = connection.execute("""

            SELECT investigations.*,

                EXISTS (
                    SELECT 1
                    FROM evidence_reports
                    WHERE evidence_reports.investigation_id
                        = investigations.id
                ) AS report_available

            FROM investigations

            ORDER BY investigations.id DESC

        """).fetchall()

        return [dict(row) for row in rows]


# =====================================
# COMPLETE EVIDENCE REPORT STORAGE
# =====================================

def initialize_report_storage():

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS evidence_reports (

                    investigation_id INTEGER PRIMARY KEY,

                    report_json TEXT NOT NULL,

                    saved_at TEXT NOT NULL,

                    FOREIGN KEY (investigation_id)
                    REFERENCES investigations(id)

                )
            """)


# SAVE COMPLETE REPORT

def save_evidence_report(investigation_id, report):

    saved_at = datetime.now(timezone.utc).isoformat()

    report_json = json.dumps(
        report,
        ensure_ascii=False
    )

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""
                INSERT INTO evidence_reports (
                    investigation_id,
                    report_json,
                    saved_at
                )
                VALUES (?, ?, ?)

                ON CONFLICT(investigation_id)
                DO UPDATE SET
                    report_json = excluded.report_json,
                    saved_at = excluded.saved_at

            """, (
                investigation_id,
                report_json,
                saved_at
            ))

            connection.execute("""
                UPDATE investigations
                SET status = ?
                WHERE id = ?
            """, (
                report["status"],
                investigation_id
            ))


# RETRIEVE COMPLETE REPORT

def get_evidence_report(investigation_id):

    with closing(get_connection()) as connection:

        row = connection.execute("""
            SELECT report_json, saved_at
            FROM evidence_reports
            WHERE investigation_id = ?
        """, (investigation_id,)).fetchone()

        if row is None:
            return None

        report = json.loads(row["report_json"])

        report["saved_at"] = row["saved_at"]

        return report

# =====================================
# DELETE INVESTIGATION
# =====================================

def delete_investigation(investigation_id):

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""

                DELETE FROM evidence_reports

                WHERE investigation_id = ?

            """, (investigation_id,))

            cursor = connection.execute("""

                DELETE FROM investigations

                WHERE id = ?

            """, (investigation_id,))

            return cursor.rowcount > 0
