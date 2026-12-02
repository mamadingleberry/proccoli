// Proccoli in a browser: summary tiles, a usage chart and the busiest
// processes, from this computer's recorder. Reads only; nothing leaves
// this computer.

import { drawChart } from "./chart.js";

// Okabe–Ito (color-blind safe), for light and dark pages: every one of
// its eight that reads on the page, so seven devices don't repeat a color.
const COLORS = {
  light: ["#0072b2", "#d55e00", "#009e73", "#e69f00", "#cc79a7", "#56b4e9", "#000000"],
  dark: ["#56b4e9", "#e69f00", "#009e73", "#f0e442", "#cc79a7", "#d55e00", "#ffffff"],
};
const KIND_ORDER = ["cpu", "memory", "gpu", "drive", "network", "bluetooth", "battery"];
const PROCESS_EVERY_MS = 2000;
const LIVE_KEPT = 600;            // live points kept per device

const PROTOCOL_MAJOR = 1;      // the readings messages this page reads
const state = {
  devices: [],                    // as the recorder describes them, in tile order
  readings: {},                   // id -> latest reading
  history: null,                  // the latest /api/history answer
  live: {},                       // id -> [[timeMs, percent], ...] since it
  range: "1h",
  running: null,
};

const $ = (id) => document.getElementById(id);

function dark() {
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

function colorOf(id) {
  const palette = dark() ? COLORS.dark : COLORS.light;
  const i = state.devices.findIndex((d) => d.id === id);
  return palette[(i < 0 ? 0 : i) % palette.length];
}

function showMessage(text) {
  const m = $("message");
  m.textContent = text;
  m.hidden = !text;
}

function setStatus(text) {
  $("status").textContent = text;
}

async function api(path) {
  const r = await fetch(path, { credentials: "same-origin", cache: "no-store" });
  if (r.status === 401) {
    throw new Error("locked");
  }
  if (!r.ok) throw new Error(`${path}: ${r.status}`);
  return r.json();
}

// The token arrives in the address's #fragment, which no server sees:
// trade it for this page's cookie, then take it out of the address bar.
async function signIn() {
  const token = location.hash.slice(1);
  if (!token) return;
  history.replaceState(null, "", location.pathname);
  await fetch("/api/session", {
    credentials: "same-origin",
    cache: "no-store",
    headers: { "X-Proccoli-Token": token },
  });
}

function sortDevices(devices) {
  const rank = (d) => {
    const i = KIND_ORDER.indexOf(d.kind);
    return i < 0 ? KIND_ORDER.length : i;
  };
  return [...devices].sort((a, b) => rank(a) - rank(b)
    || String(a.sort_name || a.name).localeCompare(String(b.sort_name || b.name)));
}

function setDevices(info) {
  state.devices = sortDevices(info.devices || []);
  state.running = info.running;
  if (info.running) {
    showMessage("");
    setStatus(`${state.devices.length} devices`);
  } else {
    showMessage("Proccoli's recorder isn't running, so there are no new readings. "
      + "It starts with your session; to start it now, run: systemctl --user start proccoli");
    setStatus("Not running");
  }
  renderTiles();
  renderChart();
}

function percentText(v) {
  return v === null || v === undefined ? "–" : `${Math.round(v)} %`;
}

function renderTiles() {
  const tiles = $("tiles");
  const kept = new Set();
  for (const d of state.devices) {
    kept.add(d.id);
    let tile = tiles.querySelector(`[data-id="${CSS.escape(d.id)}"]`);
    if (!tile) {
      tile = document.createElement("div");
      tile.className = "tile";
      tile.dataset.id = d.id;
      for (const part of ["name", "value", "detail"]) {
        const el = document.createElement("div");
        el.className = part;
        tile.append(el);
      }
    }
    tiles.append(tile);           // keeps the order
    tile.style.setProperty("--swatch", colorOf(d.id));
    const snap = state.readings[d.id] || {};
    const usage = typeof snap.usage === "number" ? snap.usage : null;
    tile.querySelector(".name").textContent = d.name;
    tile.querySelector(".value").textContent = usage !== null ? percentText(usage)
      : (snap.usage_text || "–");
    tile.querySelector(".detail").textContent = snap.detail_text || d.description || "";
    tile.title = d.description || d.name;
  }
  for (const tile of [...tiles.children]) {
    if (!kept.has(tile.dataset.id)) tile.remove();
  }
}

function renderLegend() {
  const legend = $("legend");
  legend.replaceChildren(...state.devices.map((d) => {
    const li = document.createElement("li");
    li.textContent = d.name;
    li.style.setProperty("--swatch", colorOf(d.id));
    return li;
  }));
}

function renderChart() {
  const h = state.history;
  const end = Date.now();
  const start = h ? h.start : end - 3600e3;
  const series = state.devices.map((d) => {
    const recorded = h && h.devices[d.id] ? h.devices[d.id].values : [];
    const points = recorded.map((v, i) => [h.start + (i + 0.5) * h.step, v]);
    const after = h ? h.start + recorded.length * h.step : 0;
    for (const p of state.live[d.id] || []) {
      if (p[0] >= after) points.push(p);
    }
    return { color: colorOf(d.id), points };
  });
  drawChart($("chart"), start, end, series);
  renderLegend();
}

async function loadHistory() {
  try {
    state.history = await api(`/api/history?range=${encodeURIComponent(state.range)}`);
  } catch (e) {
    if (e.message === "locked") return locked();
  }
  renderChart();
}

function onReadings(event) {
  const data = JSON.parse(event.data);
  // A readings message (docs/design/PROTOCOL.md): read only our major version.
  if (!Array.isArray(data.protocol) || data.protocol[0] !== PROTOCOL_MAJOR) return;
  for (const [id, entry] of Object.entries(data.devices || {})) {
    const snap = entry || {};
    state.readings[id] = snap;
    if (typeof snap.usage === "number") {
      const line = state.live[id] || (state.live[id] = []);
      line.push([data.time, snap.usage]);
      if (line.length > LIVE_KEPT) line.splice(0, line.length - LIVE_KEPT);
    }
  }
  renderTiles();
  renderChart();
}

function formatBytes(n) {
  const units = ["B", "kB", "MB", "GB", "TB"];
  let i = 0;
  while (n >= 1000 && i < units.length - 1) {
    n /= 1000;
    i++;
  }
  return `${n.toFixed(i === 0 ? 0 : 1)} ${units[i]}`;
}

async function loadProcesses() {
  if (document.visibilityState !== "visible") return;
  let data;
  try {
    data = await api("/api/processes");
  } catch (e) {
    if (e.message === "locked") locked();
    return;
  }
  const rows = data.processes.map((p) => {
    const tr = document.createElement("tr");
    const cells = [
      [p.name, "name"], [p.user, ""], [`${p.cpu.toFixed(1)} %`, "num"],
      [formatBytes(p.memory), "num"], [p.gpu === null ? "–" : `${Math.round(p.gpu)} %`, "num"],
    ];
    for (const [text, cls] of cells) {
      const td = document.createElement("td");
      td.textContent = text;
      if (cls) td.className = cls;
      tr.append(td);
    }
    tr.title = `PID ${p.pid}`;
    return tr;
  });
  $("processes").tBodies[0].replaceChildren(...rows);
}

let isLocked = false;
function locked() {
  isLocked = true;
  setStatus("Locked");
  showMessage("This page needs its address from Proccoli: choose Open in Browser in "
    + "Proccoli's main menu, or run: proccoli --url");
}

function chooseRange(name) {
  state.range = name;
  for (const b of $("ranges").querySelectorAll("button")) {
    b.setAttribute("aria-pressed", String(b.dataset.range === name));
  }
  loadHistory();
}

async function main() {
  await signIn();
  try {
    setDevices(await api("/api/devices"));
  } catch (e) {
    if (e.message === "locked") return locked();
    showMessage("Proccoli couldn't load this page's readings. Reload to try again.");
    return;
  }
  for (const b of $("ranges").querySelectorAll("button")) {
    b.addEventListener("click", () => chooseRange(b.dataset.range));
  }
  await loadHistory();
  const live = new EventSource("/api/live");
  live.addEventListener("devices", (e) => setDevices(JSON.parse(e.data)));
  live.addEventListener("readings", onReadings);
  live.addEventListener("error", () => {
    if (!isLocked) setStatus("Reconnecting…");
  });
  loadProcesses();
  setInterval(loadProcesses, PROCESS_EVERY_MS);
  // The recorded part catches up now and then; the live points fill in between.
  setInterval(loadHistory, 30e3);
  window.addEventListener("resize", renderChart);
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    renderTiles();
    renderChart();
  });
}

main();
