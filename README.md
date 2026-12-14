# NoTally

> We count what they don't.

Independent, source-backed monitoring of the numbers governments don't publish — and the gaps they leave.

## What it tracks

- Religiously-motivated crime and attacks on places of worship (churches, mosques, synagogues), worldwide, standardized per venue and per capita
- Population shifts by religion/ethnicity — census counts plus labelled interim estimates
- Crime statistics from official feeds
- Migration, arrivals, port/border data vs published population figures
- Feed health: when an official feed quietly drops a category, we record it as a named gap

## Principles

1. **Official first.** Every number links to its primary source. Public filings and documents count as official.
2. **Gaps are findings.** A missing number is data.
3. **AI is a tool, not a source.** Cameras, manifests and local documents are used to *check* official numbers. AI-assisted figures are always labelled.
4. **Corroboration.** Single-source figures are marked LOW confidence until confirmed.
5. **Corrections published, dated, visible.**

## Status

MVP: static site, zero dependencies. Live probe queries data.police.uk directly from the visitor's browser.

## Run

```
python3 -m http.server 8080
```

Then open http://localhost:8080

## Roadmap

- [ ] Server-side aggregation job (nightly) → stored history per city/category
- [ ] US FBI NIBRS pull (hate crime by religion, incl. arson)
- [ ] Standardized "attacks per 100 places of worship" comparison across countries
- [ ] Gap-feed monitor: automated checks for dropped/changed official categories
- [ ] Public comment/corrections page