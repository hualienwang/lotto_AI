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

    @patch("src.fetch_lotto539_history.requests.get")
    def test_api_forbidden_error_explains_local_sync(self, get):
        response = requests.Response()
        response.status_code = 403
        get.side_effect = requests.HTTPError("403 Forbidden", response=response)

        with self.assertRaisesRegex(
            RuntimeError,
            r"HTTP 403.*Vercel Production.*python -m src\.fetch_lotto539_history",
        ):
            fetch_history_records()


if __name__ == "__main__":
    unittest.main()
