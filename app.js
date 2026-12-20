// ---- Ledger: what we track, with primary sources ----
const LEDGER = [
  {
    title: "Religiously-motivated crime (UK)",
    category: "crime",
    status: "ok",
    statusLabel: "OFFICIAL FEED",
    desc: "Home Office recorded hate crime, split by religion. Recorded crime ≠ all crime, but it is the official count.",
    sources: [
      { name: "gov.uk — Hate crime statistics collection", url: "https://www.gov.uk/government/collections/hate-crime-statistics" },
      { name: "ONS — Crime in England and Wales", url: "https://www.ons.gov.uk/peoplepopulationandcommunity/crimeandjustice/bulletins/crimeinenglandandwales/yearendingmarch2025" },
      { name: "data.police.uk — live police API", url: "https://data.police.uk/" },
    ],
    confidence: "HIGH — official, updated quarterly",
  },
  {
    title: "Religiously-motivated crime (US)",
    category: "crime",
    status: "ok",
    statusLabel: "OFFICIAL FEED",
    desc: "FBI NIBRS / Crime Data Explorer: bias motivation by religion, arrest and offence data, incl. arson of places of worship.",
    sources: [
      { name: "FBI Crime Data Explorer / NIBRS", url: "https://www.fbi.gov/services/cjis/ucr" },
      { name: "Bureau of Justice Statistics", url: "https://www.bjs.gov/index.cfm?ty=tp&tid=106" },
    ],
    confidence: "HIGH — official, updated monthly",
  },
  {
    title: "Population by religion & ethnicity (UK)",
    category: "demographics",
    status: "warn",
    statusLabel: "CENSUS — 10-YR CYCLE",
    desc: "ONS census is the only full religion/ethnicity count. Between censuses we track registrations, schools, and place-of-worship records as proxies — labelled as estimates.",
    sources: [
      { name: "ONS — Census", url: "https://www.ons.gov.uk/census" },
      { name: "Pew Research — Religion", url: "https://www.pewresearch.org/religion/" },
    ],
    confidence: "HIGH at census; LOW between censuses",
  },
  {
    title: "Global religious population",
    category: "demographics",
    status: "warn",
    statusLabel: "MODELLED ESTIMATES",
    desc: "UN World Population Prospects and Pew Religious Composition — modelled, not counted. We cite them but mark them as estimates.",
    sources: [
      { name: "UN World Population Prospects", url: "https://population.un.org/wpp/" },
      { name: "Pew Research — Religion", url: "https://www.pewresearch.org/religion/" },
    ],
    confidence: "MEDIUM — modelled estimates",
  },
  {
    title: "EU migration & demographics",
    category: "migration",
    status: "ok",
    statusLabel: "OFFICIAL FEED",
    desc: "Eurostat: asylum, residence permits, migration flows. Official and comparable across countries.",
    sources: [
      { publisher: "Eurostat", name: "Eurostat database", url: "https://ec.europa.eu/eurostat/web/main/data/database" },
      { publisher: "Eurostat", name: "Eurostat — official EU statistics API", url: "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/une_rt_a" },
      { name: "UN World Population Prospects — demographics", url: "https://population.un.org/wpp/" },
    ],
    confidence: "HIGH — official",
  },
];

// ---- Gap register: what nobody counts ----
const GAPS = [
  {
    title: "Church vs mosque vs synagogue attack comparison",
    status: "gap",
    desc: "No single source ranks places of worship by religion for arson/attack rates worldwide. We will build it from FBI NIBRS (US), Home Office hate crime (UK), and national police releases — standardised per 100 places of worship.",
    plan: "Cross-source standardisation; per-capita and per-venue rates.",
  },
  {
    title: "Between-census demographic drift",
    status: "gap",
    desc: "Most countries count religion/ethnicity only every 10 years. Official interim data barely exists.",
    plan: "AI-assisted reading of local records: place-of-worship registrations, school census rolls, parish/mosque/synagogue membership filings — all public documents.",
  },
  {
    title: "Port & border arrivals vs published population figures",
    status: "gap",
    desc: "Official population numbers move slower than port manifests. Arrivals data (public) can be compared against published counts to find drift.",
    plan: "Public port/landing manifests + border agency releases, reconciled against national statistics offices.",
  },
  {
    title: "Camera-based verification of official counts",
    status: "gap",
    desc: "Public CCTV, traffic cameras and event footage exist but nobody audits official numbers against them.",
    plan: "AI extraction from public camera sources, labelled AI-ASSISTED, used only to corroborate or challenge official figures.",
  },
  {
    title: "Feeds that quietly drop categories",
    status: "warn",
    desc: "Live findings: data.police.uk no longer exposes hate-crime as a filterable category; Eurostat's asylum-applicant datasets (migr_asyapp, migr_asyappctzm) return empty via the API. We record such absences.",
    plan: "Automated feed health checks; every dropped category becomes a named gap.",
  },
];

function render() {
  document.getElementById("ledger-list").innerHTML = LEDGER.map(e => card(e)).join("");
  document.getElementById("gap-list").innerHTML = GAPS.map(g =>
    `<div class="card"><h3>${g.title}<span class="badge ${g.status}">${g.status === "gap" ? "UNMONITORED" : "PARTIAL"}</span></h3><p>${g.desc}</p><p class="meta">PLAN → ${g.plan}</p></div>`
  ).join("");
}

function card(e) {
  const srcs = e.sources.map(s => `<a href="${s.url}" target="_blank" rel="noopener">${s.name}</a>`).join(" · ");
  const publishers = new Set(e.sources.map(s => s.publisher || s.name));
  const proof = `<span class="badge ok">${publishers.size} INDEPENDENT SOURCES</span>`;
  return `<div class="card"><h3>${e.title}<span class="badge ${e.status}">${e.statusLabel}</span>${proof}</h3>
    <p>${e.desc}</p>
    <p class="meta">SOURCES → ${srcs}</p>
    <p class="meta">CONFIDENCE → ${e.confidence}</p></div>`;
}

render();

function updateNav() {
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === (location.hash || "#overview")) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
}
window.addEventListener("hashchange", updateNav);
updateNav();

const el = id => document.getElementById(id);
const number = n => n.toLocaleString("en-GB");
const signed = n => (n > 0 ? "+" : "") + number(n);
const dateLabel = s => s ? new Date(s).toLocaleDateString("en-GB", {
  day: "2-digit", month: "short", year: "numeric", timeZone: "UTC"
}) : "Pending";

function node(tag, text, className = "") {
  const item = document.createElement(tag);
  item.className = className;
  item.textContent = text;
  return item;
}

function error(id, message) {
  el(id).classList.add("err");
  el(id).textContent = message;
}

async function json(url) {
  const response = await fetch(url, {signal: AbortSignal.timeout(15000)});
  if (!response.ok) throw new Error(response.status);
  return response.json();
}

function offline() {
  el("offline").hidden = false;
  error("connection", "API offline");
}

async function health() {
  try {
    const data = await json("/api/health");
    if (data.status !== "ok") throw new Error();
    el("checked").textContent = dateLabel(data.verification_date);
    el("generated").textContent = dateLabel(data.world_data_generated);
    el("count").textContent = data.sources;
    el("connection").textContent = "API online";
    el("connection").className = "ok";
    return true;
  } catch {
    offline();
    return false;
  }
}

function limitRows(container, rows, limit, label) {
  if (rows.length <= limit) return;
  const button = node("button", "", "more");
  function toggle(open) {
    for (const row of rows.slice(limit)) row.hidden = !open;
    button.setAttribute("aria-expanded", open);
    button.textContent = open ? "Show fewer" : `View all ${rows.length} ${label}`;
  }
  toggle(false);
  button.onclick = () => toggle(button.getAttribute("aria-expanded") !== "true");
  container.after(button);
}

function checkState(check) {
  if (!check) return "Missing";
  const s = check.status;
  if (Number.isInteger(s) && s >= 200 && s < 300) return "OK";
  if (s === 403 || s === 407) return "Blocked";
  return "Failed";
}

// Honest, status-derived detail. Ignores stale notes that falsely claim browser reachability.
function stateDetail(state, check) {
  if (!check) return "No check record";
  if (state === "OK") return "HTTP " + check.status;
  if (state === "Blocked") {
    return check.status === 407
      ? "407 · proxy auth — access unverified"
      : "403 · denied to this client — reason unverified";
  }
  const note = check.note && !/reachable in a browser/.test(check.note) ? check.note : null;
  return note || (check.status != null ? "HTTP " + check.status : "no response");
}

async function verification() {
  const [registry, report] = await Promise.allSettled([json("/api/sources"), json("/api/verification")]);
  const list = el("sources");
  const status = el("verify-status");
  const sources = registry.value?.sources;
  if (!sources?.length) {
    error("verify-status", "Source registry unavailable. ");
    const link = node("a", "View source links in the ledger");
    link.href = "#ledger";
    status.append(link);
    return;
  }
  const checks = report.value?.sources;
  const colors = {Failed: "err", Missing: "dim", OK: "ok", Blocked: "warn"};
  const summary = node("div", "", "summary");
  const meter = node("div", "", "meter");
  meter.setAttribute("aria-hidden", "true");
  for (const [state, color] of Object.entries(colors)) {
    const group = sources.filter(s => checkState(checks?.[s.id]) === state);
    if (!group.length) continue;
    summary.append(node("span", group.length + " " + state.toLowerCase(), color));
    for (const source of group) {
      const check = checks?.[source.id];
      meter.append(node("i", "", color));
      const row = node("li");
      const link = node("a", source.name, "source");
      link.href = source.url;
      if (source.type === "social") link.append(node("small", "Social · signal only"));
      const badge = node("span", state, "indicator " + color);
      const detail = stateDetail(state, check);
      badge.title = detail;
      row.append(link, badge);
      if (state === "Blocked" || state === "Failed" || state === "Missing") {
        row.append(node("small", detail));
      }
      list.append(row);
    }
  }
  status.replaceChildren(summary, meter);
  if (!checks) status.append(node("p", "Verification unavailable. Open the source links to check manually.", "err"));
  limitRows(list, [...list.children], Math.max(6, list.querySelectorAll(".err").length), "sources");
}

async function population() {
  const [world, history] = await Promise.allSettled([json("/api/population"), json("/api/history?limit=30")]);
  const rows = Object.values(world.value?.countries || {})
    .map(c => ({...c, pop: c["SP.POP.TOTL"], growth: c["SP.POP.GROW"]}))
    .filter(c => Number.isFinite(c.pop?.value))
    .sort((a,b) => b.pop.value - a.pop.value);
  if (!rows.length) {
    error("world-status", "Population unavailable. Run the pipeline (fetch_world_data.py) and reload.");
    return;
  }
  const data = world.value;
  el("bank").href = data.sourceUrl;
  el("bank").title = data.source;
  const years = new Set(rows.map(c => c.pop.year));
  el("world-status").textContent = `${rows.length} countries · ${years.size === 1 ? rows[0].pop.year : "Multiple years"} · Annual growth · Single source · Low confidence`;
  const entries = history.value?.entries;
  const first = entries?.[0], last = entries?.at(-1);
  const trends = entries?.length >= 2;
  if (!entries) error("history", "Snapshot history unavailable.");
  else el("history").textContent = trends
    ? `Snapshot change · ${first.date} to ${last.date}`
    : "Collecting history · Trends appear after two snapshots.";
  const table = node("table");
  table.setAttribute("aria-label", "World population and annual growth");
  const header = table.createTHead().insertRow();
  for (const title of ["Country", "Population ↓", "Growth"]) header.append(node("th", title));
  if (trends) header.append(node("th", "Change"));
  const body = table.createTBody();
  for (const {iso3, name, pop, growth} of rows) {
    const row = body.insertRow();
    const country = node("th", name || iso3);
    if (name) country.prepend(node("span", iso3, "iso"));
    row.append(country);
    const value = row.insertCell();
    value.textContent = number(pop.value);
    if (years.size > 1) value.append(node("small", pop.year));
    const bar = node("i");
    bar.style.width = pop.value / rows[0].pop.value * 100 + "%";
    value.append(bar);
    const rate = row.insertCell();
    if (Number.isFinite(growth?.value)) {
      rate.textContent = (growth.value > 0 ? "+" : "") + growth.value.toFixed(2) + "%";
      rate.className = growth.value < 0 ? "err" : "ok";
      if (growth.year !== pop.year) rate.append(node("small", growth.year));
    } else rate.textContent = "—";
    if (trends) {
      const start = first.populations[iso3], end = last.populations[iso3];
      row.insertCell().textContent = Number.isFinite(start) && Number.isFinite(end) ? signed(end - start) : "—";
    }
  }
  el("world-results").append(table);
  limitRows(el("world-results"), [...body.rows], 8, "countries");
}

const online = health();
verification();
population();

async function feed(path, link, direct, parseDirect) {
  link.href = direct;
  if (await online) {
    try {
      const data = await json("/api/" + path);
      return {data, label: data.cache_age_s ? `Cached · ${number(data.cache_age_s)}s old` : "API"};
    } catch (failure) {
      // A failed upstream request can still come from a healthy API.
      if (await health()) throw failure;
    }
  }
  return {data: parseDirect(await json(direct)), label: "Direct feed"};
}

function crimeCounts(records) {
  const counts = Object.create(null);
  for (const {category} of records) counts[category] = (counts[category] || 0) + 1;
  return {total: records.length, hate_crime: counts["hate-crime"] || 0, by_category: counts};
}

function breakdown(container, values, suffix = "") {
  const list = node("dl");
  for (const [key, value] of values.sort((a,b) => b[1] - a[1])) {
    list.append(node("dt", key.replaceAll("-", " ")), node("dd", number(value) + suffix));
  }
  container.append(list);
}

const month = el("month");
const now = new Date();
month.max = now.toISOString().slice(0,7);
now.setUTCMonth(now.getUTCMonth() - 3, 1);
month.value = now.toISOString().slice(0,7);
month.onchange = probe;
probe();

async function probe() {
  const date = month.value;
  const results = el("probe-results");
  results.replaceChildren();
  const status = el("probe-status");
  status.classList.remove("err");
  if (!month.validity.valid) {
    error("probe-status", "Choose a valid month.");
    return;
  }
  status.textContent = "Loading police records…";
  const query = "?lat=51.5&lng=-0.1&date=" + date;
  try {
    const {data, label} = await feed("crime" + query, el("police"),
      "https://data.police.uk/api/crimes-street/all-crime" + query, crimeCounts);
    if (date !== month.value) return;
    status.textContent = label + " · " + date + " · Single source · Low confidence";
    breakdown(results, [["Total crimes", data.total], ["Hate crime", data.hate_crime]]);
    if (data.hate_crime === 0) {
      results.append(node("p", "Gap · This feed no longer breaks out religion. Zero tagged records does not rule out hate crime.", "warn"));
    }
    breakdown(results, Object.entries(data.by_category));
  } catch {
    if (date === month.value) error("probe-status", "Police feed unavailable. Check data.police.uk or try another month.");
  }
}

async function eurostat() {
  const query = "time=2024&geo=DE&geo=FR&geo=IT&age=Y20-64&sex=T&unit=PC_ACT";
  try {
    const {data, label} = await feed("eurostat/une_rt_a?" + query, el("estat"),
      "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/une_rt_a?format=JSON&lang=en&" + query,
      raw => ({data: raw}));
    // Only geography varies. JSON-stat positions follow the returned index.
    const d = data.data;
    const geo = d.dimension.geo.category;
    const rates = Object.entries(geo.index)
      .map(([code, i]) => {
        const flag = d.extension?.status?.label?.[d.status?.[i]];
        const name = geo.label?.[code] || code;
        return [flag ? name + " · " + flag : name, d.value[i]];
      })
      .filter(([, value]) => Number.isFinite(value));
    if (!rates.length) throw new Error();
    breakdown(el("eurostat-results"), rates, "%");
    el("eurostat-status").textContent = label + " · une_rt_a · Single source · Low confidence";
  } catch {
    error("eurostat-status", "Rates unavailable. Check Eurostat dataset une_rt_a.");
  }
}
eurostat();
