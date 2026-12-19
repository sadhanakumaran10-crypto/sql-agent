
import sqlite3

def get_schema(db_path):
    # mode=ro opens the database read-only: first safety layer
    conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
    cur = conn.cursor()
    tables = [r[0] for r in cur.execute(
        'SELECT name FROM sqlite_master WHERE type = ? AND name NOT LIKE ?',
        ('table', 'sqlite_%'))]
    parts = []
    for t in tables:
        quoted_t = '"' + t.replace('"', '""') + '"'
        cols = cur.execute(f'PRAGMA table_info({quoted_t})').fetchall()
        fks = cur.execute(f'PRAGMA foreign_key_list({quoted_t})').fetchall()
        line = f'TABLE {t} (' + ', '.join(f'{c[1]} {c[2]}' for c in cols) + ')'
        if fks:
            line += '\n  FOREIGN KEYS: ' + '; '.join(f'{f[3]} -> {f[2]}.{f[4]}' for f in fks)
        parts.append(line)
    conn.close()
    return '\n'.join(parts)

if __name__ == '__main__':
    print(get_schema('data/chinook.db'))
