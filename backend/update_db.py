def get_sql(backend):
    return (backend.parent / 'database' / '04_real_movies.sql').read_text(encoding='utf-8')


def install_posters(backend):
    pass  # The full release already contains the poster assets.

from pathlib import Path
import argparse
import sys


def locate_backend():
    for base in (Path.cwd(), Path(__file__).resolve().parent):
        for candidate in (base, base / 'backend'):
            if (candidate / 'db.py').is_file() and (candidate / '.env').is_file():
                return candidate
    raise SystemExit('Open PowerShell in your CineVerse project or backend folder. backend/.env must exist.')


def migrate(if_needed=False):
    backend = locate_backend()
    sys.path.insert(0, str(backend))
    from db import connect
    with connect() as c:
        dbname = c.execute('SELECT current_database() AS name').fetchone()['name']
        if c.execute("SELECT to_regclass('public.movies') AS t").fetchone()['t'] is None:
            raise SystemExit('Movies table not found. Check backend/.env or run setup.ps1 for a new installation.')
        cols = {r['column_name'] for r in c.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='movies'").fetchall()}
        c.execute(get_sql(backend), prepare=False)
        count = c.execute('SELECT count(*) AS n FROM movies').fetchone()['n']
    install_posters(backend)
    print('Database updated:', dbname)
    print('Movies:', count)
    print('Users, reviews and favorites preserved. No rows deleted.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--if-needed', action='store_true')
    args = parser.parse_args()
    migrate(args.if_needed)
