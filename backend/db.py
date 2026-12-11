import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row
load_dotenv(Path(__file__).with_name('.env'))
def connect(database=None, autocommit=False):
    return psycopg.connect(host=os.getenv('DB_HOST','127.0.0.1'), port=int(os.getenv('DB_PORT','5432')), dbname=database or os.getenv('DB_NAME','cineverse'), user=os.getenv('DB_USER','postgres'), password=os.getenv('DB_PASSWORD',''), row_factory=dict_row, autocommit=autocommit, connect_timeout=5)
def query(sql, args=(), one=False):
    with connect() as c:
        cur=c.execute(sql,args)
        return (cur.fetchone() if one else cur.fetchall()) if cur.description else None
