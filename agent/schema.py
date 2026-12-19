
import sqlite3


def get_schema(db_path):
    # Open the database in read-only mode.
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)

    try:
        # Extra protection: prevent database modifications.
        conn.execute("PRAGMA query_only = ON")

        cur = conn.cursor()

        tables = [
            r[0]
            for r in cur.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = ? AND name NOT LIKE ?",
                ("table", "sqlite_%")
            )
        ]

        parts = []

        for table in tables:
            quoted_table = '"' + table.replace('"', '""') + '"'

            columns = cur.execute(
                f"PRAGMA table_info({quoted_table})"
            ).fetchall()

            foreign_keys = cur.execute(
                f"PRAGMA foreign_key_list({quoted_table})"
            ).fetchall()

            line = (
                f"TABLE {table} ("
                + ", ".join(
                    f"{column[1]} {column[2]}"
                    for column in columns
                )
                + ")"
            )

            if foreign_keys:
                line += "\n  FOREIGN KEYS: " + "; ".join(
                    f"{fk[3]} -> {fk[2]}.{fk[4]}"
                    for fk in foreign_keys
                )

            parts.append(line)

        return "\n".join(parts)

    finally:
        # Always close the connection, even if an error occurs.
        conn.close()


if __name__ == "__main__":
    print(get_schema("data/chinook.db"))
