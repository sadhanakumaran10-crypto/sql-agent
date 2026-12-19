
import os
import sqlite3
import tempfile
import time

MAX_UPLOAD_BYTES = 25 * 1024 * 1024
ALLOWED_EXTENSIONS = (".db", ".sqlite", ".sqlite3")
TIMEOUT_S = 5


def save_uploaded_database(uploaded_file):
    filename = uploaded_file.name.lower()

    if not filename.endswith(ALLOWED_EXTENSIONS):
        raise ValueError("Please upload a .db, .sqlite, or .sqlite3 file.")

    data = uploaded_file.getvalue()

    if not data:
        raise ValueError("The uploaded file is empty.")

    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError("Database must be smaller than 25 MB.")

    if not data.startswith(b"SQLite format 3\x00"):
        raise ValueError("This file is not a valid SQLite database.")

    temp = tempfile.NamedTemporaryFile(
        prefix="querypilot_",
        suffix=".db",
        delete=False
    )

    db_path = temp.name

    try:
        with temp:
            temp.write(data)

        conn = sqlite3.connect(
            f"file:{db_path}?mode=ro",
            uri=True
        )

        try:
            conn.execute("PRAGMA query_only = ON")
            conn.execute("PRAGMA trusted_schema = OFF")

            start = time.monotonic()
            conn.set_progress_handler(
                lambda: 1 if time.monotonic() - start > TIMEOUT_S else 0,
                10000
            )

            check = conn.execute("PRAGMA quick_check").fetchone()

            if not check or check[0] != "ok":
                raise ValueError("The database failed its integrity check.")

            tables = conn.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                AND name NOT LIKE 'sqlite_%'
                """
            ).fetchall()

            if not tables:
                raise ValueError("This database does not contain any user tables.")

        finally:
            conn.close()

        return db_path

    except Exception:
        if os.path.exists(db_path):
            os.remove(db_path)
        raise
