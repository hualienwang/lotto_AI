import unittest
from unittest.mock import patch

import requests

from src.fetch_lotto539_history import fetch_history_records


class FetchHistoryTest(unittest.TestCase):
    @patch("src.fetch_lotto539_history.requests.get")
    def test_api_request_error_preserves_diagnostic(self, get):
        get.side_effect = requests.ConnectTimeout("connection timed out")

        with self.assertRaisesRegex(
            RuntimeError,
            r"ConnectTimeout.*connection timed out",
        ):
            fetch_history_records()


if __name__ == "__main__":
    unittest.main()
