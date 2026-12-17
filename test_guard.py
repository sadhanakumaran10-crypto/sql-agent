
from agent.guard import validate, UnsafeSQL

bad = ['DROP TABLE Customer', 'SELECT 1; DELETE FROM Track',
       'DELETE FROM Customer', 'PRAGMA table_info(Track)',
       'UPDATE Track SET Name = 1']
for sql in bad:
    try:
        validate(sql)
        print('NOT BLOCKED:', sql)
    except UnsafeSQL:
        print('blocked:', sql)

validate('SELECT a.Name FROM Artist a JOIN Album b ON a.ArtistId = b.ArtistId')
print('good query passed')
