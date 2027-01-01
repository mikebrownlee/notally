"""Offline regression tests for World Bank data fetching and history updates.

No network, no dependencies. Verifies that:
  - fetch_world_data uses mrnev=1 (most recent non-empty value) rather than
    hardcoding year = today.year - 1 (which wipes data every Jan 1 until the
    World Bank publishes the prior year's figures)
  - extract_latest_by_country parses the actual published year and skips nulls
  - update_history replaces same-date entries instead of duplicating them
"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fetch_world_data import WB, extract_latest_by_country, update_history


class WorldDataTests(unittest.TestCase):
    def test_url_uses_mrnev(self):
        self.assertIn("mrnev=1", WB)
        self.assertNotIn("date={year}", WB)

    def test_extract_latest_by_country_reads_published_year(self):
        payload = [
            {"page": 1, "lastupdated": "2026-12-16"},
            [
                {"countryiso3code": "GBR", "country": {"value": "United Kingdom"}, "date": "2026", "value": None},
                {"countryiso3code": "GBR", "country": {"value": "United Kingdom"}, "date": "2025", "value": 69502000},
                {"countryiso3code": "FRA", "country": {"value": "France"}, "date": "2025", "value": 68997455},
            ],
        ]
        self.assertEqual(
            extract_latest_by_country(payload),
            {
                "GBR": (2025, 69502000, "United Kingdom"),
                "FRA": (2025, 68997455, "France"),
            },
        )

    def test_extract_latest_by_country_handles_empty_payload(self):
        self.assertEqual(extract_latest_by_country([{"page": 0, "total": 0}, None]), {})
        self.assertEqual(extract_latest_by_country([{"page": 1}, []]), {})
        self.assertEqual(extract_latest_by_country({"error": "bad"}), {})

    def test_update_history_replaces_same_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "history.jsonl")
            with open(path, "w") as f:
                f.write(json.dumps({"date": "2026-12-31", "populations": {"GBR": 69502000}}) + "\n")
                f.write(json.dumps({"date": "2027-01-01", "populations": {}}) + "\n")
            update_history(path, {"date": "2027-01-01", "populations": {"GBR": 69502000}})
            with open(path) as f:
                rows = [json.loads(line) for line in f if line.strip()]
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["date"], "2026-12-31")
            self.assertEqual(rows[1], {"date": "2027-01-01", "populations": {"GBR": 69502000}})


if __name__ == "__main__":
    unittest.main()
