
from .schema import get_schema
from .llm import ask
from .guard import validate, UnsafeSQL
from .executor import run_query

FENCE = chr(96) * 3

PROMPT = '''You are a SQLite expert. Using only the tables and columns in the
schema below, write ONE read-only SQLite query that answers the question.
Return only the SQL. No explanation, no markdown fences.

SCHEMA:
{schema}

QUESTION: {question}
SQL:'''

def clean(text):
    # models sometimes wrap SQL in markdown fences; remove them
    text = text.strip()
    if text.startswith(FENCE):
        text = text.strip(chr(96))
        if text.lower().startswith('sql'):
            text = text[3:]
    return text.strip()

def answer(question, db_path='data/chinook.db'):
    schema = get_schema(db_path)
    sql = clean(ask(PROMPT.format(schema=schema, question=question)))
    try:
        validate(sql)
    except UnsafeSQL as e:
        return {'sql': sql, 'ok': False, 'error': str(e)}
    return {'sql': sql, **run_query(db_path, sql)}

if __name__ == '__main__':
    for q in ['How many customers are there?',
              'Top 5 artists by number of tracks',
              'Total sales per country, highest first',
              'Delete all customers']:
        print(q)
        print(answer(q))
        print()
