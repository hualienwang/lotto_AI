import argparse
import sqlite3
from pathlib import Path

from src.database import connect_db

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_SQLITE_PATH = PROJECT_ROOT / "lotto-539.db"


def migrate(sqlite_path):
    sqlite_path = Path(sqlite_path)
    if not sqlite_path.is_file():
        raise FileNotFoundError(f"SQLite database not found: {sqlite_path}")

    source = sqlite3.connect(sqlite_path)
    source.row_factory = sqlite3.Row
    try:
        rows = source.execute(
            'SELECT "期別", "開獎日", "大小順序", "頭獎中獎注數" FROM history'
        ).fetchall()
    finally:
        source.close()

    db = connect_db()
    try:
        db.executemany(
            """
            INSERT INTO history ("期別", "開獎日", "大小順序", "頭獎中獎注數")
            VALUES (%s, %s, %s, %s)
            ON CONFLICT ("期別") DO UPDATE SET
                "開獎日" = EXCLUDED."開獎日",
                "大小順序" = EXCLUDED."大小順序",
                "頭獎中獎注數" = EXCLUDED."頭獎中獎注數"
            """,
            [tuple(row) for row in rows],
        )
        db.commit()
    finally:
        db.close()

    return len(rows)


def main():
    parser = argparse.ArgumentParser(
        description="Copy the SQLite history table into PostgreSQL."
    )
    parser.add_argument(
        "--sqlite",
        default=str(DEFAULT_SQLITE_PATH),
        help="Path to the source SQLite database (default: lotto-539.db)",
    )
    args = parser.parse_args()

    count = migrate(args.sqlite)
    print(f"Migrated {count} history records to PostgreSQL.")


if __name__ == "__main__":
    main()
