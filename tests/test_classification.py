"""Offline regression tests for source-verification classification.

No network, no dependencies. Proves that 403/407 records are classified as
'blocked' (access unverified for this client), NOT as live/ok — even when a
stale historical note claims 'reachable in a browser'. 407 is proxy auth;
403 does not prove why access was denied.
"""
import os
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from verify_sources import check, classify, summarize

STALE = "live (bot-protected, reachable in a browser)"


class ClassifyTests(unittest.TestCase):
    def test_2xx_is_ok(self):
        self.assertEqual(classify(200)[0], "ok")
        self.assertEqual(classify(204)[0], "ok")

    def test_403_blocked_not_live(self):
        cat, msg = classify(403, STALE)
        self.assertEqual(cat, "blocked")
        self.assertNotIn("reachable", msg.lower())
        self.assertIn("403", msg)

    def test_407_blocked_proxy_auth(self):
        cat, msg = classify(407, STALE)
        self.assertEqual(cat, "blocked")
        self.assertIn("proxy auth", msg.lower())
        self.assertNotIn("reachable", msg.lower())

    def test_other_failures(self):
        self.assertEqual(classify(500)[0], "failed")
        self.assertEqual(classify(404)[0], "failed")
        self.assertEqual(classify(None, "timeout")[0], "failed")

    def test_stale_note_never_claims_live(self):
        for st in (403, 407, 503, None):
            self.assertNotIn("reachable", classify(st, STALE)[1])
        self.assertEqual(classify("200")[0], "failed")

    def test_http_errors_do_not_record_a_live_note(self):
        source = {"id": "test", "url": "https://example.test"}
        for status in (403, 407, 503):
            error = HTTPError(source["url"], status, "denied", {}, None)
            with patch("urllib.request.urlopen", side_effect=error):
                sid, code, note = check(source)
            self.assertEqual((sid, code), ("test", status))
            self.assertEqual(note, classify(status)[1] if status in (403, 407) else None)


class SummarizeTests(unittest.TestCase):
    def test_counts_separate_categories(self):
        checks = {
            "a": {"status": 200},
            "b": {"status": 403, "note": STALE},
            "c": {"status": 407, "note": STALE},
            "d": {"status": 500},
            "e": {"status": None, "note": "timeout"},
        }
        counts = summarize(checks, ["a", "b", "c", "d", "e", "f"])
        self.assertEqual(counts, {"ok": 1, "blocked": 2, "failed": 2, "missing": 1})

    def test_old_records_not_counted_as_live(self):
        checks = {"x": {"status": 403, "note": STALE}, "y": {"status": 407, "note": STALE}}
        counts = summarize(checks, ["x", "y"])
        self.assertEqual(counts["ok"], 0)
        self.assertEqual(counts["blocked"], 2)


if __name__ == "__main__":
    unittest.main()
