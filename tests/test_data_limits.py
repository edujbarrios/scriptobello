"""UTF-8 byte budget tests for explicit data exports."""
import csv
import io
import json
import unittest
from unittest.mock import patch

from scriptobello import data


class DataLimitTests(unittest.TestCase):
    def test_csv_counts_utf8_bytes_and_crlf(self):
        rows = [{"é": "東京"}, {"é": 'a,"b"'}]
        result = data._csv(rows)
        self.assertEqual(list(csv.DictReader(io.StringIO(result.decode(), newline=""))), rows)
        with patch.object(data, "MAX_EXPORT_BYTES", len(result)):
            self.assertEqual(data._csv(rows), result)
        with patch.object(data, "MAX_EXPORT_BYTES", len(result) - 1):
            with self.assertRaisesRegex(ValueError, "exceeds 1 MiB"):
                data._csv(rows)

    def test_csv_rejects_oversize_header_before_visiting_rows(self):
        with patch.object(data, "MAX_EXPORT_BYTES", 8):
            with self.assertRaisesRegex(ValueError, "exceeds 1 MiB"):
                data._csv([{"東京東京": object()}])

    def test_json_includes_trailing_newline_in_byte_budget(self):
        value = {"city": "東京"}
        result = data._json(value)
        self.assertEqual(json.loads(result), value)
        self.assertTrue(result.endswith(b"\n"))
        with patch.object(data, "MAX_EXPORT_BYTES", len(result)):
            self.assertEqual(data._json(value), result)
        with patch.object(data, "MAX_EXPORT_BYTES", len(result) - 1):
            with self.assertRaisesRegex(ValueError, "exceeds 1 MiB"):
                data._json(value)
