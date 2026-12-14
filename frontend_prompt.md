You are building the NoTally frontend. NoTally is an independent, source-backed data-monitoring site: "We count what they don't." It tracks the numbers governments don't publish — religiously-motivated crime, attacks on places of worship (churches, mosques, synagogues), population/demographic shifts, migration — worldwide. Every number must trace to a human-published official source. AI never generates a statistic; it only monitors and cross-checks.

## Current state (read these first)
- `index.html`, `app.js`, `style.css` — the existing static frontend (single page, dark theme, monospace numerals). Read them to match the visual identity.
- `backend/server.py` — a FastAPI backend that is the single source of truth for data. Read it to learn the API.
- `data/sources.json`, `data/verification.json`, `data/world.json` — the data files the backend serves.

## The backend API (consume this, not upstream directly)
The backend runs at `/api/*`. Endpoints:
- `GET /api/health` → `{status, verification_date, world_data_generated, sources}`
- `GET /api/sources` → the source registry `{note, sources:[{id,name,type,url}]}` where type is official|api|social
- `GET /api/verification` → `{generated, checkedDate, sources:{id:{status,note}}}` (per-source liveness)
- `GET /api/population` → `{generated, source, sourceUrl, countries:{ISO3:{iso3,name,SP.POP.TOTL:{label,year,value},SP.POP.GROW:{...}}}}`
- `GET /api/crime?lat=&lng=&date=YYYY-MM` → `{total, by_category:{...}, hate_crime, cache_age_s}` (UK police street crime)
- `GET /api/eurostat/{dataset}?time=2024&geo=DE&geo=FR&age=Y20-64&sex=T&unit=PC_ACT` → `{dataset, data:<raw Eurostat JSON>, cache_age_s}`
- `GET /api/history?limit=30` → `{entries:[{date, populations:{ISO3:number}}]}` (time-series snapshots)

## What to build
Replace/augment the frontend so it is driven by the backend API. Requirements:
1. **Dashboard status bar**: show health (verification date, world-data date, source count) from `/api/health`.
2. **Source verification panel**: list every source from `/api/sources` with its live/dead status from `/api/verification`. Mark dead/broken sources clearly. This is the "multi-proof" layer — make it prominent.
3. **World population table**: from `/api/population`, sorted by population, showing country name, population, and annual growth %. Include the source link.
4. **Trends**: from `/api/history`, show how population changed across snapshots (a simple sparkline or delta per country). If history has <2 entries, show a "collecting history" note.
5. **UK crime probe**: let the user pick a month; call `/api/crime` for a major city (London lat=51.5 lng=-0.1) and show total, hate-crime count, and the category breakdown. If hate-crime is 0, surface a "gap" note (the feed no longer breaks out religion).
6. **Eurostat panel**: call `/api/eurostat/une_rt_a` for a few EU countries (unemployment, age 20–64) and display the rates.
7. **Ledger + Gap register**: keep the existing ledger (each claim shows its ≥2 independent sources) and gap register from the current app.js. Preserve them.
8. **Method section**: keep the existing principles, especially: "No AI in the numbers", "Multi-proof (≥2 sources)", "Social = signal, not fact".

## Hard rules
- **No AI-generated numbers.** Every figure comes from an API response. If a fetch fails, show an explicit error state with the official source link — never fabricate a value.
- **Graceful degradation**: if the backend is unreachable, show a clear "backend offline" banner and, where the upstream supports CORS (data.police.uk, Eurostat), fall back to fetching it directly so the page still works. World Bank does NOT support CORS — for population, if the backend is down, show the "run the pipeline" note.
- **Accessibility**: semantic HTML, keyboard-navigable, sufficient contrast, `aria-live` for async status updates. The existing dark theme is fine; keep contrast WCAG-friendly.
- **Performance**: no heavy frameworks. Vanilla JS or a tiny helper. Keep it a static page served by the backend.
- Keep the existing brand: wordmark "NO/TALLY", tagline "We count what they don't.", dark background, monospace numerals, orange accent.

## Deliverable
Update `index.html`, `app.js`, and `style.css` (or add files) so the site works against the backend. Do not change `backend/server.py` unless you find a real bug. Do not invent data. Test that the page loads and renders from the API by running the backend locally:
  `.venv/bin/uvicorn backend.server:app --host 127.0.0.1 --port 8100`
and opening http://127.0.0.1:8100/. Verify each panel populates (or shows its graceful error state).

Commit your work on your branch with a clear message. Report what you built, what renders, and any backend bug you had to fix.