# """
# SQLite persistence for tailoring jobs.

# This module is deliberately small: one table, plain SQL, no ORM.
# The API layer treats it as the source of truth for job status and results.
# """

# import json
# import sqlite3
# from contextlib import contextmanager
# from datetime import datetime, timezone
# from pathlib import Path
# from typing import Any, Dict, Iterator, Optional

# DB_PATH = Path(__file__).resolve().parent / "resume_agent.db"

# JSON_FIELDS = {"jd_requirements", "matched_items", "resume_content"}
# UPDATABLE_FIELDS = {
#     "status",
#     "jd_requirements",
#     "matched_items",
#     "resume_content",
#     "pdf_path",
#     "error",
# }


# def utc_now() -> str:
#     """Return the current UTC time as an ISO-8601 string."""
#     return datetime.now(timezone.utc).isoformat()


# @contextmanager
# def get_connection() -> Iterator[sqlite3.Connection]:
#     """Open a SQLite connection, commit on success, and always close it."""
#     connection = sqlite3.connect(DB_PATH)
#     connection.row_factory = sqlite3.Row
#     try:
#         with connection:
#             yield connection
#     finally:
#         connection.close()


# def init_db() -> None:
#     """Create the jobs table if it does not exist yet."""
#     with get_connection() as connection:
#         connection.execute(
#             """
#             CREATE TABLE IF NOT EXISTS jobs (
#                 id TEXT PRIMARY KEY,
#                 jd_text TEXT NOT NULL,
#                 status TEXT NOT NULL DEFAULT 'running',
#                 jd_requirements TEXT,
#                 matched_items TEXT,
#                 resume_content TEXT,
#                 pdf_path TEXT,
#                 error TEXT,
#                 created_at TEXT NOT NULL,
#                 updated_at TEXT NOT NULL
#             )
#             """
#         )
#         connection.execute(
#             "CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs(created_at)"
#         )


# def create_job(job_id: str, jd_text: str) -> None:
#     """Insert a new running job."""
#     now = utc_now()
#     with get_connection() as connection:
#         connection.execute(
#             """
#             INSERT INTO jobs (id, jd_text, status, created_at, updated_at)
#             VALUES (?, ?, ?, ?, ?)
#             """,
#             (job_id, jd_text, "running", now, now),
#         )


# def update_job(job_id: str, **fields: Any) -> None:
#     """Update one or more allowed job fields."""
#     unknown_fields = set(fields) - UPDATABLE_FIELDS
#     if unknown_fields:
#         raise ValueError(
#             f"Unknown job fields: {', '.join(sorted(unknown_fields))}"
#         )
#     if not fields:
#         return

#     assignments = []
#     values = []

#     for field, value in fields.items():
#         if hasattr(value, "model_dump"):
#             value = value.model_dump()
#         if field in JSON_FIELDS and value is not None:
#             value = json.dumps(value)

#         assignments.append(f"{field} = ?")
#         values.append(value)

#     assignments.append("updated_at = ?")
#     values.append(utc_now())
#     values.append(job_id)

#     with get_connection() as connection:
#         connection.execute(
#             f"UPDATE jobs SET {', '.join(assignments)} WHERE id = ?",
#             values,
#         )


# def get_job(job_id: str) -> Optional[Dict[str, Any]]:
#     """Return one job with JSON columns decoded, or None if it does not exist."""
#     with get_connection() as connection:
#         row = connection.execute(
#             "SELECT * FROM jobs WHERE id = ?",
#             (job_id,),
#         ).fetchone()

#     if row is None:
#         return None

#     job = dict(row)
#     for field in JSON_FIELDS:
#         if job.get(field):
#             job[field] = json.loads(job[field])
#     return job


import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any ,Dict , Iterator,Optional


DB_PATH=Path(__file__).resolve().parent / "resume_agent.db"

JSON_FIELDS={"jd_requirements","matched_items","resume_content"}
UPDATABLE_FIELDS={"status","jd_requirements","matched_items","resume_content","pdf_path","error"}

def utc_now()->str:
    return datetime.now(timezone.utc).isoformat()

@contextmanager
def  get_connection()->Iterator[sqlite3.Connection]:
    connection=sqlite3.connect(DB_PATH)
    connection.row_factory=sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()

def init_db()-> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                jd_text TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'running',
                jd_requirements TEXT,
                matched_items TEXT,
                resume_content TEXT,
                pdf_path TEXT,
                error TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs(created_at)"
        )
        
    
def create_job(job_id:str ,jd_text:str)-> None:
    now=utc_now()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO jobs (id,jd_text,status,created_at,updated_at)
            VALUES (?,?,?,?,?)
            """
            ,(job_id,jd_text,"running",now,now),
            )


def update_job(job_id: str, **fields: Any) -> None:
    unknown = set(fields) - UPDATABLE_FIELDS
    if unknown:
        raise ValueError(f"Unknown job fields: {', '.join(sorted(unknown))}")

    if not fields:
        return

    assignments = []
    values = []

    for field, value in fields.items():
        if hasattr(value, "model_dump"):
            value = value.model_dump()
        if field in JSON_FIELDS and value is not None:
            value = json.dumps(value)

        assignments.append(f"{field} = ?")
        values.append(value)

    assignments.append("updated_at = ?")
    values.append(utc_now())
    values.append(job_id)

    with get_connection() as connection:
        connection.execute(
            f"UPDATE jobs SET {', '.join(assignments)} WHERE id = ?",
            values,
        )
            

def get_job(job_id:str) -> Optional[Dict[str,Any]]:
    with get_connection() as connection:
        row=connection.execute(
            "SELECT * FROM jobs WHERE id=?",
            (job_id,),
        ).fetchone()

        if row is None:
            return None
        
        job=dict(row)
        for field in JSON_FIELDS:
            if job.get(field):
                job[field]=json.loads(job[field])
        return job