#!/usr/bin/env python3
"""NoTally nightly data fetcher.

Pulls official statistics from sources that block browser CORS (World Bank)
and writes them to data/world.json, which the static site reads.
No dependencies beyond stdlib.
"""
import json
import time
import urllib.request
from datetime import date

# Countries with mission-relevant demographics/religion context.
COUNTRIES = [
    "GBR", "FRA", "DEU", "POL", "ITA", "ESP", "NLD", "SWE", "TUR", "UKR",
    "USA", "CAN", "BRA", "MEX", "IND", "PAK", "BGD", "IDN", "MYS", "NGA",
    "EGY", "SAU", "IRQ", "IRN", "ISR", "ZAF", "KEN", "AUS", "JPN", "RUS",
]

INDICATORS = {
    "SP.POP.TOTL": "Population, total",
    "SP.POP.GROW": "Population growth (annual %)",
}

WB = "https://api.worldbank.org/v2/country/{iso}/indicator/{ind}?mrnev=1&format=json&per_page=100"


def fetch(url, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "NoTally/1.0 (data pipeline)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(2 * (i + 1))


def extract_latest_by_country(data):
    """Return {iso3: (year, value, country_name)} for non-null World Bank rows."""
    found = {}
    if not isinstance(data, list) or len(data) < 2 or not isinstance(data[1], list):
        return found
    for row in data[1]:
        if not isinstance(row, dict) or row.get("value") is None:
            continue
        iso = row.get("countryiso3code")
        if not iso or iso in found:
            continue
        try:
            year = int(row["date"])
        except (KeyError, TypeError, ValueError):
            continue
        name = (row.get("country") or {}).get("value")
        found[iso] = (year, row["value"], name)
    return found


def update_history(path, snapshot):
    """Append today's snapshot or replace an existing entry for the same date."""
    lines = []
    try:
        with open(path) as f:
            lines = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        pass
    kept = []
    for line in lines:
        try:
            if json.loads(line).get("date") == snapshot["date"]:
                continue
        except json.JSONDecodeError:
            pass
        kept.append(line)
    kept.append(json.dumps(snapshot))
    with open(path, "w") as f:
        f.write("\n".join(kept) + "\n")


def main():
    out = {
        "generated": date.today().isoformat(),
        "source": "World Bank open data (official, public domain)",
        "sourceUrl": "https://data.worldbank.org",
        "countries": {iso: {"iso3": iso} for iso in COUNTRIES},
    }
    codes = ";".join(COUNTRIES)
    for ind, label in INDICATORS.items():
        found = {}
        try:
            found = extract_latest_by_country(fetch(WB.format(iso=codes, ind=ind)))
        except Exception as e:
            print(f"WARN batch {ind}: {e}")
        # Fall back per-country for any ISO3 omitted from the batch response.
        for iso in COUNTRIES:
            if iso in found:
                continue
            try:
                single = extract_latest_by_country(fetch(WB.format(iso=iso, ind=ind)))
                if iso in single:
                    found[iso] = single[iso]
            except Exception as e:  # one country failing must not kill the run
                print(f"WARN {iso} {ind}: {e}")
        for iso in COUNTRIES:
            if iso not in found:
                continue
            year, value, name = found[iso]
            entry = out["countries"][iso]
            entry[ind] = {"label": label, "year": year, "value": value}
            entry.setdefault("name", name or iso)

    populations = {
        iso: e["SP.POP.TOTL"]["value"]
        for iso, e in out["countries"].items()
        if e.get("SP.POP.TOTL")
    }
    if not populations:
        raise SystemExit("ERROR: no World Bank population values returned; keeping existing data/world.json")

    with open("data/world.json", "w") as f:
        json.dump(out, f, indent=1)

    # append or update today's time-series snapshot for /api/history
    snapshot = {
        "date": date.today().isoformat(),
        "populations": populations,
    }
    update_history("data/history.jsonl", snapshot)

    print(f"wrote data/world.json — {len(populations)}/{len(out['countries'])} countries populated")


if __name__ == "__main__":
    main()