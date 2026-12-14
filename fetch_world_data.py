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

WB = "https://api.worldbank.org/v2/country/{iso}/indicator/{ind}?date={year}&format=json"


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


def main():
    year = date.today().year - 1
    out = {
        "generated": date.today().isoformat(),
        "source": "World Bank open data (official, public domain)",
        "sourceUrl": "https://data.worldbank.org",
        "countries": {},
    }
    for iso in COUNTRIES:
        entry = {"iso3": iso}
        for ind, label in INDICATORS.items():
            try:
                data = fetch(WB.format(iso=iso, ind=ind, year=year))
                if isinstance(data, list) and len(data) > 1 and data[1]:
                    entry[ind] = {"label": label, "year": year, "value": data[1][0]["value"]}
                    entry.setdefault("name", data[1][0].get("country", {}).get("value", iso))
            except Exception as e:  # one country failing must not kill the run
                print(f"WARN {iso} {ind}: {e}")
        out["countries"][iso] = entry

    with open("data/world.json", "w") as f:
        json.dump(out, f, indent=1)

    # append a time-series snapshot for /api/history
    snapshot = {
        "date": date.today().isoformat(),
        "populations": {iso: e["SP.POP.TOTL"]["value"] for iso, e in out["countries"].items() if e.get("SP.POP.TOTL")},
    }
    with open("data/history.jsonl", "a") as f:
        f.write(json.dumps(snapshot) + "\n")

    print(f"wrote data/world.json — {len(out['countries'])} countries")


if __name__ == "__main__":
    main()