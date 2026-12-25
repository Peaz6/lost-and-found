import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://lostfound:lostfound@127.0.0.1:5433/lostfound")


def connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row, autocommit=True)


def create_tables():
    with connect() as conn:
        conn.execute((Path(__file__).parent / "schema.sql").read_text())
