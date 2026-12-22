#!/usr/bin/env python3
import argparse
import csv
import re
from pathlib import Path

from src.database import connect_db


def parse_numbers(numbers_text):
    numbers = []
    for value in re.split(r"[\s,，]+", str(numbers_text).strip()):
        if not value:
            continue
        try:
            number = int(value.strip())
        except ValueError:
            continue
        if 1 <= number <= 39 and number not in numbers:
            numbers.append(number)
    return numbers


def import_csv_to_db(csv_path):
    csv_path = Path(csv_path)
    print(f"Importing {csv_path} to PostgreSQL...")

    db = connect_db()
    processed = 0
    try:
        with csv_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
            for row in csv.DictReader(csv_file):
                try:
                    period = row["期別"].strip()
                    draw_date = row["開獎日期"].strip()
                    numbers = []
                    for index in range(1, 6):
                        value = row.get(f"獎號{index}", "").strip()
                        if value:
                            numbers.extend(parse_numbers(value))

                    sorted_numbers = ",".join(
                        f"{number:02d}" for number in sorted(set(numbers))
                    )
                    try:
                        prize_count = int(row.get("頭獎中獎注數", 0) or 0)
                    except (TypeError, ValueError):
                        prize_count = 0
                except (KeyError, TypeError, ValueError) as exc:
                    print(f"Skipping invalid row {row}: {exc}")
                    continue

                db.execute(
                    """
                    INSERT INTO history ("期別", "開獎日", "大小順序", "頭獎中獎注數")
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT ("期別") DO UPDATE SET
                        "開獎日" = EXCLUDED."開獎日",
                        "大小順序" = EXCLUDED."大小順序",
                        "頭獎中獎注數" = EXCLUDED."頭獎中獎注數"
                    """,
                    (period, draw_date, sorted_numbers, prize_count),
                )
                processed += 1

        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

    print(f"Processed {processed} records.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import a CSV file into PostgreSQL.")
    parser.add_argument(
        "csv_path",
        nargs="?",
        default=str(Path(__file__).parent / "lotto-539.csv"),
        help="CSV file to import",
    )
    args = parser.parse_args()
    import_csv_to_db(args.csv_path)
