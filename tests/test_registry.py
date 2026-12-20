"""NoTally registry regression check — offline, stdlib-only, no network.

Validates data/sources.json against data/verification.json for:
  - duplicate source IDs or URLs
  - malformed source entries
  - invalid URL format (scheme/host check, no request made)
  - sources missing a verification record
  - verification records orphaned from the registry

Run: python3 -m unittest discover tests -v
"""
import json
import os
import unittest
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VALID_TYPES = {"official", "api", "paper", "social"}


def validate(sources_doc, verification_doc):
    """Return a list of problem strings; empty list means consistent."""
    problems = []
    sources = sources_doc.get("sources")
    if not isinstance(sources, list) or not sources:
        return ["registry: 'sources' missing or empty"]

    seen_ids, seen_urls = {}, {}
    for i, s in enumerate(sources):
        if not isinstance(s, dict):
            problems.append(f"source[{i}]: expected a record")
            continue
        sid = s.get("id")
        url = s.get("url")
        if not all(isinstance(value, str) and value.strip() for value in (sid, s.get("name"), url)):
            problems.append(f"source[{i}]: missing id/name/url")
            continue
        if sid in seen_ids:
            problems.append(f"duplicate id: {sid} (entries {seen_ids[sid]} and {i})")
        seen_ids[sid] = i
        key = url.rstrip("/")
        if key in seen_urls:
            problems.append(f"duplicate url: {url} (ids {seen_urls[key]} and {sid})")
        seen_urls[key] = sid
        if not isinstance(s.get("type"), str) or s["type"] not in VALID_TYPES:
            problems.append(f"source[{sid}]: unknown type {s['type']!r}")
        try:
            parsed = urllib.parse.urlparse(url)
        except ValueError:
            problems.append(f"source[{sid}]: unparseable url {url!r}")
            continue
        if parsed.scheme not in ("http", "https") or not parsed.hostname or any(ch.isspace() for ch in url):
            problems.append(f"source[{sid}]: invalid url {url!r}")

    checks = verification_doc.get("sources")
    if not isinstance(checks, dict):
        return problems + ["verification: 'sources' map missing"]

    for sid in seen_ids:
        if sid not in checks:
            problems.append(f"missing verification record: {sid}")
    for vid, rec in checks.items():
        if vid not in seen_ids:
            problems.append(f"orphaned verification record: {vid}")
        elif not isinstance(rec, dict) or ("status" not in rec):
            problems.append(f"malformed verification record: {vid}")
    return problems


class RegistryTests(unittest.TestCase):
    def test_live_files_are_consistent(self):
        with open(os.path.join(ROOT, "data", "sources.json")) as f:
            sources_doc = json.load(f)
        with open(os.path.join(ROOT, "data", "verification.json")) as f:
            verification_doc = json.load(f)
        self.assertTrue(sources_doc["sources"], "registry must not be empty")
        self.assertTrue(verification_doc.get("checkedDate"), "verification must have a date")
        problems = validate(sources_doc, verification_doc)
        self.assertEqual(problems, [], "registry problems: " + "; ".join(problems))

    def test_catches_duplicate_ids(self):
        doc = {"sources": [{"id": "a", "name": "A", "type": "official", "url": "https://x.test/"}] * 2}
        ver = {"sources": {"a": {"status": 200}}}
        problems = validate(doc, ver)
        self.assertTrue(any("duplicate id: a" in p for p in problems), problems)

    def test_catches_duplicate_urls(self):
        doc = {"sources": [
            {"id": "a", "name": "A", "type": "official", "url": "https://x.test/"},
            {"id": "b", "name": "B", "type": "official", "url": "https://x.test"},
        ]}
        ver = {"sources": {"a": {"status": 200}, "b": {"status": 200}}}
        problems = validate(doc, ver)
        self.assertTrue(any("duplicate url" in p for p in problems), problems)

    def test_catches_missing_and_orphaned_verification(self):
        doc = {"sources": [
            {"id": "a", "name": "A", "type": "official", "url": "https://a.test/"},
            {"id": "b", "name": "B", "type": "official", "url": "https://b.test/"},
        ]}
        ver = {"sources": {"a": {"status": 200}, "ghost": {"status": 404}}}
        problems = validate(doc, ver)
        self.assertTrue(any("missing verification record: b" in p for p in problems), problems)
        self.assertTrue(any("orphaned verification record: ghost" in p for p in problems), problems)

    def test_catches_invalid_urls(self):
        doc = {"sources": [
            {"id": "a", "name": "A", "type": "official", "url": "not-a-url"},
            {"id": "b", "name": "B", "type": "official", "url": "ftp://x.test/"},
        ]}
        ver = {"sources": {"a": {"status": 200}, "b": {"status": 200}}}
        problems = validate(doc, ver)
        self.assertEqual(len([p for p in problems if "invalid url" in p]), 2, problems)

    def test_catches_malformed_entries(self):
        doc = {"sources": [{"id": "a", "name": "A"}, {"id": "", "name": "X", "url": "https://x.test/"}]}
        ver = {"sources": {"a": {"status": 200}}}
        problems = validate(doc, ver)
        self.assertTrue(problems, "expected problems for malformed entries")


if __name__ == "__main__":
    unittest.main()
