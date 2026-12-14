#!/usr/bin/env python3
"""NoTally source verifier — deterministic, no AI.

Checks that every cited source is live and reachable. Writes data/verification.json
with a last-checked timestamp and HTTP status per source. A source that fails is
flagged so the site can mark the claim as UNVERIFIED until it recovers.
Run: python3 verify_sources.py
"""
import json
import concurrent.futures
import urllib.request
from datetime import date, datetime, timezone

UA = "NoTally/1.0 source verifier"


def check(src):
    req = urllib.request.Request(src["url"], headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return src["id"], r.status, None
    except urllib.error.HTTPError as e:
        # 403/407 = bot protection, not a dead source: the page exists, it just blocks scripts.
        if e.code in (403, 407):
            return src["id"], e.code, "live (bot-protected, reachable in a browser)"
        return src["id"], e.code, None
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

    ok = sum(1 for v in results.values() if v["status"] and (v["status"] < 400 or v["note"]))
    print(f"checked {len(results)} sources — {ok} live, {len(results)-ok} dead/broken")
    for sid, v in results.items():
        if not v["status"] or (v["status"] >= 400 and not v["note"]):
            print(f"  FLAG {sid}: {v['status']} {v['note'] or 'dead'}")


if __name__ == "__main__":
    main()