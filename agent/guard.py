
import sqlglot
from sqlglot import exp

class UnsafeSQL(Exception):
    pass

BLOCKED = (exp.Insert, exp.Update, exp.Delete, exp.Drop,
           exp.Create, exp.Alter, exp.Command)

def validate(sql):
    try:
        statements = [s for s in sqlglot.parse(sql, read='sqlite') if s]
    except sqlglot.errors.ParseError as e:
        raise UnsafeSQL(f'Could not parse SQL: {e}')
    if len(statements) != 1:
        raise UnsafeSQL('Exactly one statement is allowed.')
    stmt = statements[0]
    if not isinstance(stmt, (exp.Select, exp.Union)):
        raise UnsafeSQL('Only SELECT queries are allowed.')
    if stmt.find(*BLOCKED):
        raise UnsafeSQL('Query contains a blocked operation.')
    return sql
