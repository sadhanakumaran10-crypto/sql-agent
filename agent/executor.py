
import sqlite3
import time

MAX_ROWS = 200
TIMEOUT_S = 5


def run_query(db_path, sql, max_rows=MAX_ROWS):
    conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
    start = time.time()

    # Stop any query that runs longer than TIMEOUT_S seconds.
    conn.set_progress_handler(
        lambda: 1 if time.time() - start > TIMEOUT_S else 0,
        10000
    )

    try:
        cur = conn.execute(sql)
        cols = [d[0] for d in cur.description] if cur.description else []

        # Fetch one extra row to detect whether results were truncated.
        rows = cur.fetchmany(max_rows + 1)
        truncated = len(rows) > max_rows
        rows = rows[:max_rows]

        return {
            'ok': True,
            'columns': cols,
            'rows': rows,
            'truncated': truncated
        }

    except Exception as e:
        return {'ok': False, 'error': str(e)}

    finally:
        conn.close()
