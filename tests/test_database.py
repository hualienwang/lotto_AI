import os
import unittest
from unittest.mock import Mock, patch

from psycopg.rows import dict_row

from src.database import connect_db
from src.fetch_lotto539_history import save_history


class DatabaseTest(unittest.TestCase):
    def test_connect_db_requires_database_url(self):
        with patch.dict(
            os.environ,
            {
                "DATABASE_URL": "",
                "POSTGRES_URL": "",
                "POSTGRES_URL_NON_POOLING": "",
            },
        ):
            with self.assertRaisesRegex(RuntimeError, "DATABASE_URL"):
                connect_db()

    @patch("src.database.psycopg.connect")
    def test_connect_db_initializes_postgres_schema(self, connect):
        connection = Mock()
        connect.return_value = connection

        with patch.dict(
            os.environ, {"DATABASE_URL": "postgresql://user:pass@localhost/lotto"}
        ):
            result = connect_db()

        self.assertIs(result, connection)
        connect.assert_called_once_with(
            "postgresql://user:pass@localhost/lotto", row_factory=dict_row
        )
        self.assertEqual(2, connection.execute.call_count)
        connection.commit.assert_called_once()

    @patch("src.database.psycopg.connect")
    def test_connect_db_uses_vercel_postgres_url(self, connect):
        connection = Mock()
        connect.return_value = connection

        with patch.dict(
            os.environ,
            {
                "DATABASE_URL": "",
                "POSTGRES_URL": "postgresql://user:pass@localhost/vercel",
                "POSTGRES_URL_NON_POOLING": "",
            },
        ):
            result = connect_db()

        self.assertIs(result, connection)
        connect.assert_called_once_with(
            "postgresql://user:pass@localhost/vercel", row_factory=dict_row
        )

    @patch("src.database.psycopg.connect")
    def test_connect_db_uses_non_pooling_url_as_fallback(self, connect):
        connection = Mock()
        connect.return_value = connection

        with patch.dict(
            os.environ,
            {
                "DATABASE_URL": "",
                "POSTGRES_URL": "",
                "POSTGRES_URL_NON_POOLING": "postgresql://user:pass@localhost/direct",
            },
        ):
            result = connect_db()

        self.assertIs(result, connection)
        connect.assert_called_once_with(
            "postgresql://user:pass@localhost/direct", row_factory=dict_row
        )

    def test_save_history_counts_only_new_periods(self):
        connection = Mock()
        new_record = Mock()
        new_record.fetchone.return_value = {"期別": "115000308"}
        duplicate_record = Mock()
        duplicate_record.fetchone.return_value = None
        connection.execute.side_effect = [new_record, duplicate_record]
        records = [
            {
                "期別": "115000308",
                "開獎日": "2026-12-22",
                "大小順序": "1 2 3 4 5",
                "頭獎中獎注數": 0,
            },
            {
                "期別": "115000307",
                "開獎日": "2026-12-21",
                "大小順序": "6 7 8 9 10",
                "頭獎中獎注數": 1,
            },
        ]

        inserted_count = save_history(connection, records)

        self.assertEqual(1, inserted_count)
        self.assertEqual(2, connection.execute.call_count)
        self.assertIn("ON CONFLICT", connection.execute.call_args_list[0].args[0])


if __name__ == "__main__":
    unittest.main()
