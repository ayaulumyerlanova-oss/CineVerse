from pathlib import Path
import os
from psycopg import sql
from db import connect
name=os.getenv('DB_NAME','cineverse')
with connect('postgres',autocommit=True) as c:
    if not c.execute('SELECT 1 FROM pg_database WHERE datname=%s',(name,)).fetchone():
        c.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(name)))
root=Path(__file__).resolve().parent.parent/'database'
with connect() as c:
    if c.execute("SELECT to_regclass('public.movies') AS t").fetchone()['t'] is None:
        for f in ('01_schema.sql','02_seed.sql'):
            c.execute((root/f).read_text(encoding='utf-8'),prepare=False)
            print('OK:',f)
    c.execute((root/'04_real_movies.sql').read_text(encoding='utf-8'),prepare=False)
    print('OK: 04_real_movies.sql')
    print('Movies:',c.execute('SELECT count(*) AS n FROM movies').fetchone()['n'])
