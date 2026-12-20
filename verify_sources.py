#!/usr/bin/env python3
"""NoTally source verifier — deterministic, no AI.

Checks the HTTP response for each cited source. Writes data/verification.json
with a last-checked timestamp and HTTP status per source. A source that fails is
flagged so the site can mark the claim as UNVERIFIED until it recovers.
Run: python3 verify_sources.py
"""
import json
import concurrent.futures
import urllib.request
from datetime import date, datetime, timezone

UA = "NoTally/1.0 source verifier"


def classify(status, note=None):
    """Status-derived category; the stored note is never trusted for the category.

    Returns (category, message). category in {ok, blocked, failed}.
    'blocked' = access unverified for this client (403/407) — NOT proven reachable.
    407 is proxy auth; 403 does not prove why access was denied.
    """
    if not isinstance(status, int):
        return "failed", note if note and "reachable in a browser" not in note else "no response"
    if 200 <= status < 300:
        return "ok", None
    if status == 407:
        return "blocked", "407 proxy auth — access unverified"
    if status == 403:
        return "blocked", "403 denied to this client — reason unverified"
    return "failed", f"HTTP {status}"


def summarize(checks, source_ids):
    """Count sources into ok / blocked / failed / missing. 'missing' = no record."""
    counts = {"ok": 0, "blocked": 0, "failed": 0, "missing": 0}
    for sid in source_ids:
        rec = checks.get(sid)
        if rec is None:
            counts["missing"] += 1
        else:
            counts[classify(rec.get("status"), rec.get("note"))[0]] += 1
    return counts


def check(src):
    req = urllib.request.Request(src["url"], headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return src["id"], r.status, None
    except urllib.error.HTTPError as e:
        category, detail = classify(e.code)
        return src["id"], e.code, detail if category == "blocked" else None
    except Exception as e:
        return src["id"], None, str(e)[:120]


def main():
    with open("data/sources.json") as f:
        data = json.load(f)
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for sid, status, note in ex.map(check, data["sources"]):
            results[sid] = {"status": status, "note": note}

    out = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "checkedDate": date.today().isoformat(),
        "sources": results,
    }
    with open("data/verification.json", "w") as f:
        json.dump(out, f, indent=1)

    ids = [s["id"] for s in data["sources"]]
    counts = summarize(results, ids)
    print(f"checked {len(results)} sources — "
          f"{counts['ok']} ok (2xx), "
          f"{counts['blocked']} blocked (403/407, access unverified), "
          f"{counts['failed']} failed, "
          f"{counts['missing']} missing")
    for sid, v in results.items():
        cat, msg = classify(v["status"], v["note"])
        if cat != "ok":
            print(f"  {cat.upper()} {sid}: {msg}")


if __name__ == "__main__":
    main()
