
import sqlite3, time

MAX_ROWS = 200
TIMEOUT_S = 5

def run_query(db_path, sql):
    conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
    start = time.time()

    # stop any query that runs longer than TIMEOUT_S seconds
    conn.set_progress_handler(
        lambda: 1 if time.time() - start > TIMEOUT_S else 0, 10000)

    try:
        cur = conn.execute(sql)
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = cur.fetchmany(MAX_ROWS)
        return {'ok': True, 'columns': cols, 'rows': rows,
                'truncated': len(rows) == MAX_ROWS}
    except Exception as e:
        return {'ok': False, 'error': str(e)}
    finally:
        conn.close()
