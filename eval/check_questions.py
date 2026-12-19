
import sqlite3
from eval.questions import QUESTIONS

conn = sqlite3.connect('data/chinook.db')

for i, q in enumerate(QUESTIONS, 1):
    try:
        conn.execute(q['gold_sql']).fetchall()
        print(f"PASS {i}: {q['question']}")
    except Exception as e:
        print(f"FAIL {i}: {q['question']}")
        print("Error:", e)

conn.close()
