import os
from dotenv import load_dotenv

import psycopg
from flask import g
from psycopg.rows import dict_row
from .utils import parse_numbers

load_dotenv()


def connect_db():
    database_url = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL")
        or os.getenv("POSTGRES_URL_NON_POOLING")
    )
    if not database_url:
        raise RuntimeError(
            "Set DATABASE_URL, POSTGRES_URL, or POSTGRES_URL_NON_POOLING "
            "to connect to PostgreSQL."
        )

    db = psycopg.connect(database_url, row_factory=dict_row)
    try:
        db.execute("""
            CREATE TABLE IF NOT EXISTS history (
                "期別" TEXT PRIMARY KEY,
                "開獎日" TEXT NOT NULL,
                "大小順序" TEXT NOT NULL,
                "頭獎中獎注數" INTEGER NOT NULL
            )
            """)
        db.execute(
            'CREATE INDEX IF NOT EXISTS idx_history_draw_date ON history ("開獎日")'
        )
        db.commit()
    except Exception:
        db.close()
        raise

    return db


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = connect_db()
    return db


def load_draws():
    db = get_db()
    rows = db.execute(
        'SELECT "期別", "大小順序", "開獎日" FROM history ORDER BY "期別" DESC'
    ).fetchall()
    return [
        {
            "period": row["期別"],
            "numbers": parse_numbers(row["大小順序"]),
            "draw_date": row["開獎日"],
        }
        for row in rows
    ]
