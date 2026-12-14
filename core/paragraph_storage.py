
import json
import hashlib

from datetime import datetime, timezone
from contextlib import closing

from core.database import get_connection


# =====================================
# PARAGRAPH REPORT DATABASE
# =====================================

def initialize_paragraph_storage():

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""

                CREATE TABLE IF NOT EXISTS paragraph_reports (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    paragraph TEXT NOT NULL,

                    paragraph_hash TEXT NOT NULL,

                    language TEXT NOT NULL,

                    total_claims INTEGER NOT NULL,

                    report_json TEXT NOT NULL,

                    created_at TEXT NOT NULL

                )

            """)


# =====================================
# SAVE CONSOLIDATED REPORT
# =====================================

def save_paragraph_report(report):

    paragraph = report["original_paragraph"]

    paragraph_hash = hashlib.sha256(
        paragraph.encode("utf-8")
    ).hexdigest()

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    report_json = json.dumps(
        report,
        ensure_ascii=False
    )

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute("""

                INSERT INTO paragraph_reports (

                    paragraph,

                    paragraph_hash,

                    language,

                    total_claims,

                    report_json,

                    created_at

                )

                VALUES (?, ?, ?, ?, ?, ?)

            """, (

                paragraph,

                paragraph_hash,

                report.get("language", "Unknown"),

                len(report.get("claims", [])),

                report_json,

                created_at

            ))

            return cursor.lastrowid


# =====================================
# RETRIEVE COMPLETE PARAGRAPH REPORT
# =====================================

def get_paragraph_report(paragraph_id):

    with closing(get_connection()) as connection:

        row = connection.execute("""

            SELECT *

            FROM paragraph_reports

            WHERE id = ?

        """, (paragraph_id,)).fetchone()


    if row is None:
        return None

    report = json.loads(
        row["report_json"]
    )

    report["paragraph_id"] = row["id"]

    report["report_id"] = (
        f"PB-{row['id']:03d}"
    )

    report["paragraph_hash"] = (
        row["paragraph_hash"]
    )

    report["created_at"] = row["created_at"]

    return report


# =====================================
# PARAGRAPH INVESTIGATION HISTORY
# =====================================

def get_paragraph_history():

    with closing(get_connection()) as connection:

        rows = connection.execute("""

            SELECT

                id,

                paragraph,

                paragraph_hash,

                language,

                total_claims,

                created_at

            FROM paragraph_reports

            ORDER BY id DESC

        """).fetchall()

    return [

        {

            **dict(row),

            "report_id": f"PB-{row['id']:03d}"

        }

        for row in rows

    ]


# =====================================
# DELETE PARAGRAPH REPORT
# =====================================

def delete_paragraph_report(paragraph_id):

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute("""

                DELETE FROM paragraph_reports

                WHERE id = ?

            """, (paragraph_id,))

            return cursor.rowcount > 0
