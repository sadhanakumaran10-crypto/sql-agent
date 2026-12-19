
from .schema import get_schema
from .llm import ask
from .guard import validate, UnsafeSQL
from .executor import run_query

FENCE = chr(96) * 3


PROMPT = '''You are an expert SQLite text-to-SQL engineer.

Write exactly ONE read-only SQLite SELECT query that answers the question.

IMPORTANT OUTPUT-COLUMN RULES:

1. Return all columns needed to fully answer the question.
2. If the question asks "how many", include COUNT in SELECT.
3. If the question asks for "most" or "fewest", include
   both the entity name and the count used for ranking.
4. If the question asks for an average, include the AVG value
   in SELECT with a meaningful alias.
5. If the question asks about total spending, include SUM
   in SELECT with a meaningful alias.
6. If the question asks about revenue or sales, include
   the calculated revenue in SELECT.
7. If a numeric measure is used to filter or compare results,
   include that measure in SELECT as well.
8. If the question asks which invoices exceed a total threshold,
   include both the invoice ID and invoice total.
9. If the question asks which customers exceed a spending
   threshold, include their names and total spending.
10. If the question asks about the number of distinct items,
    include the corresponding COUNT(DISTINCT ...) in SELECT.
11. Do not include unnecessary columns.
12. Never use SELECT *.
13. Use GROUP BY for aggregate calculations.
14. Use HAVING to filter aggregate values.
15. Use ORDER BY for sorting and ranking.
16. Use LIMIT when a specific number of results is requested.
17. Convert milliseconds into minutes when requested.
18. Use only tables and columns in the provided schema.
19. Use valid SQLite syntax.
20. Return SQL only, without explanations or markdown fences.
21. When a question asks for entities satisfying a numerical
    aggregate condition, include both the entity columns and
    the aggregate value used in the condition in SELECT.

ADDITIONAL STRICT OUTPUT RULES:

21. For questions asking for the "most" or "fewest"
    entities, return both the entity name and its count.
    Examples: most albums, most tracks, most customers.

22. For questions asking which artists have an average
    track duration above a threshold, return the artist
    name and the average duration in minutes.

23. For questions asking which genres generated sales
    above a threshold, return the genre name and calculated
    revenue using SUM(UnitPrice * Quantity).

24. For questions asking which customers spent more than
    the average amount spent by all customers, return
    FirstName, LastName, and their total spending.
    However, for customers who spent more than a fixed
    dollar amount, return only FirstName and LastName.

25. For questions asking which customers purchased music
    from more than a specified number of genres, return
    FirstName, LastName, and COUNT(DISTINCT GenreId)
    with an appropriate alias.

26. Do not return aggregate values merely because they
    are used in HAVING or WHERE. Include them when they
    are part of the expected answer, as specified above.

27. For all other questions, return exactly the columns
    requested. Do not add IDs or calculated columns
    unless they are requested or required by these rules.
Examples:
- More than 5 genres: include COUNT(DISTINCT GenreId).
- Spending more than $40: include SUM(Total).
- Average duration longer than 5 minutes: include AVG(Milliseconds).
- Sales greater than $100: include SUM(UnitPrice * Quantity).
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

def answer(question, db_path='data/chinook.db', max_rows=200):
    schema = get_schema(db_path)
    sql = clean(ask(PROMPT.format(schema=schema, question=question)))

    try:
        validate(sql)
    except UnsafeSQL as e:
        return {'sql': sql, 'ok': False, 'error': str(e)}

    return {
        'sql': sql,
        **run_query(db_path, sql, max_rows=max_rows)
    }

REPAIR_PROMPT = '''The SQLite query below failed or returned nothing useful.

SCHEMA:
{schema}

QUESTION: {question}
PREVIOUS SQL: {sql}
PROBLEM: {problem}

Write a corrected SQLite query. Return only the SQL.'''


def answer_with_repair(question, db_path='data/chinook.db',
                       max_attempts=3, max_rows=200):
    schema = get_schema(db_path)
    sql = clean(ask(PROMPT.format(schema=schema, question=question)))
    attempts = []

    for i in range(max_attempts):
        try:
            validate(sql)
        except UnsafeSQL as e:
            return {
                'sql': sql,
                'ok': False,
                'error': str(e),
                'attempts': attempts
            }

        result = run_query(db_path, sql, max_rows=max_rows)
        attempts.append({
            'sql': sql,
            'error': result.get('error')
        })

        if (result['ok'] and result['rows']) or i == max_attempts - 1:
            return {'sql': sql, 'attempts': attempts, **result}

        problem = result.get('error') or 'The query returned zero rows.'

        sql = clean(ask(REPAIR_PROMPT.format(
            schema=schema,
            question=question,
            sql=sql,
            problem=problem
        )))
CLARIFY_PROMPT = '''Decide if this question can be answered from the schema without guessing.

SCHEMA:
{schema}

QUESTION: {question}

Reply with exactly CLEAR if it can be answered. Otherwise reply with ASK: followed by one short clarifying question.'''


def needs_clarification(question, db_path='data/chinook.db'):
    reply = ask(CLARIFY_PROMPT.format(
        schema=get_schema(db_path),
        question=question
    )).strip()

    return reply[4:].strip() if reply.startswith('ASK:') else None
if __name__ == '__main__':
    for q in ['How many customers are there?',
              'Top 5 artists by number of tracks',
              'Total sales per country, highest first',
              'Delete all customers']:
        print(q)
        print(answer(q))
        print()
