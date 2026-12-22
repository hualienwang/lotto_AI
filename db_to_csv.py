#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path

from psycopg import sql

from src.database import connect_db


def export_postgres_to_csv(csv_path: Path, table_name: str = "history") -> None:
    csv_path = csv_path.resolve()
    db = connect_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(
                sql.SQL("SELECT * FROM {} ORDER BY {} DESC").format(
                    sql.Identifier(table_name), sql.Identifier("期別")
                )
            )
            rows = cursor.fetchall()
            if not rows:
                raise ValueError(f"No rows found in table: {table_name}")

            headers = [description.name for description in cursor.description]
    finally:
        db.close()

    size_order_index = headers.index("大小順序") if "大小順序" in headers else None
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(headers)
        for row in rows:
            values = list(row.values())
            if size_order_index is not None and values[size_order_index] is not None:
                values[size_order_index] = values[size_order_index].replace(" ", ",")
            writer.writerow(values)

    print(f"Exported {len(rows)} rows from PostgreSQL to {csv_path.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export PostgreSQL records to CSV.")
    parser.add_argument(
        "--csv",
        default=str(Path(__file__).parent / "lotto-539.csv"),
        help="Output CSV path",
    )
    args = parser.parse_args()
    export_postgres_to_csv(Path(args.csv))
