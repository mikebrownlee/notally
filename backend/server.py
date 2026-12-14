"""NoTally backend — aggregation API over official sources.

Serves:
  GET /api/health        pipeline + verification status
  GET /api/sources       source registry (data/sources.json)
  GET /api/verification  last source check results
  GET /api/population    World Bank population data (data/world.json)
  GET /api/crime         UK police street crime, server-side (no CORS limits)
  GET /api/eurostat      Eurostat proxy
  GET /api/history       accumulated time-series snapshots
  GET /                  static frontend

File-based storage. No database. Run:
  .venv/bin/uvicorn backend.server:app --host 127.0.0.1 --port 8100
"""
import json
import time
import urllib.request
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE_DIR = DATA / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
CACHE_TTL = 6 * 3600  # 6 hours

app = FastAPI(title="NoTally API", version="0.1.0")
app.mount("/static", StaticFiles(directory=ROOT), name="static")


def load(name, default=None):
    p = DATA / name
    if p.exists():
        return json.loads(p.read_text())
    return default if default is not None else {}


def cached_fetch(key, url, ttl=CACHE_TTL):
    """GET a URL with on-disk caching. Returns (data, cached_age_seconds)."""
    p = CACHE_DIR / (key + ".json")
    if p.exists():
        age = time.time() - p.stat().st_mtime
        if age < ttl:
            return json.loads(p.read_text()), int(age)
    req = urllib.request.Request(url, headers={"User-Agent": "NoTally/1.0 backend"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
    except Exception as e:
        if p.exists():
            return json.loads(p.read_text()), int(time.time() - p.stat().st_mtime)
        raise HTTPException(502, f"upstream fetch failed: {e}")
    p.write_text(json.dumps(data))
    return data, 0


@app.get("/api/health")
def health():
    ver = load("verification.json")
    world = load("world.json")
    return {
        "status": "ok",
        "verification_date": ver.get("checkedDate"),
        "world_data_generated": world.get("generated"),
        "sources": len(load("sources.json").get("sources", [])),
    }


@app.get("/api/sources")
def sources():
    return load("sources.json")


@app.get("/api/verification")
def verification():
    v = load("verification.json")
    if not v:
        raise HTTPException(404, "verification not yet run")
    return v


@app.get("/api/population")
def population():
    w = load("world.json")
    if not w:
        raise HTTPException(404, "world data not yet generated")
    return w


@app.get("/api/crime")
def crime(lat: float = Query(...), lng: float = Query(...), date: str = Query(..., pattern=r"^\d{4}-\d{2}$")):
    key = f"crime_{lat}_{lng}_{date}"
    url = f"https://data.police.uk/api/crimes-street/all-crime?lat={lat}&lng={lng}&date={date}"
    data, age = cached_fetch(key, url)
    counts = {}
    hate = 0
    for c in data:
        counts[c["category"]] = counts.get(c["category"], 0) + 1
        if c["category"] == "hate-crime":
            hate += 1
    return {"total": len(data), "by_category": counts, "hate_crime": hate, "cache_age_s": age}


@app.get("/api/eurostat/{dataset}")
async def eurostat(dataset: str, request: Request):
    # Forward the caller's raw query string verbatim so repeated params
    # (geo=DE&geo=FR) and filters survive untouched.
    raw = request.url.query
    key = f"eurostat_{dataset}_{abs(hash(raw)) % 10**8}"
    sep = "&" if raw else ""
    url = f"https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{dataset}?format=JSON&lang=en{sep}{raw}"
    data, age = cached_fetch(key, url)
    return {"dataset": dataset, "data": data, "cache_age_s": age}


@app.get("/api/history")
def history(limit: int = Query(30, le=365)):
    p = DATA / "history.jsonl"
    if not p.exists():
        return {"entries": []}
    lines = p.read_text().strip().splitlines()
    return {"entries": [json.loads(x) for x in lines[-limit:]]}


@app.get("/")
def index():
    return FileResponse(ROOT / "index.html")