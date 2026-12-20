import "./base.css";
import "./site.css";
import { loadData, type StudyData, type SeedCase } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

const PREFS_KEY = "simple-bench-prefs";
const SAVED_SEED = 2001;
// The claims whose setting the bench shows: the 21-seed primary result and the closed-form mechanism.
const EXPORT_CLAIMS = ["C2", "C3", "C5", "C8"];

const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#app");
const fmt = (x: number) => x.toFixed(4);

interface Prefs { seed: number; compare: number | null }

let data: StudyData;
let selected = 0;
let compareIndex: number | null = null;
let playback: Playback | undefined;

function caseAt(i: number): SeedCase { return data.cases[i]; }
function indexOfSeed(seed: number | null | undefined): number { return data.cases.findIndex((c) => c.seed === seed); }

function renderSavedExample(): void {
  const c = caseAt(indexOfSeed(SAVED_SEED));
  $("#case-text").textContent = fmt(c.bias_text);
  $("#case-code").textContent = fmt(c.bias_code);
  $("#case-d").textContent = fmt(c.d);
}

function buildSeedList(): void {
  const list = $("#seed-list");
  list.replaceChildren(...data.cases.map((c, i) => {
    const label = document.createElement("label");
    label.className = "seed";
    const input = document.createElement("input");
    input.type = "radio";
    input.name = "seed";
    input.id = `seed-${c.seed}`;
    input.value = String(i);
    input.addEventListener("change", () => { playback?.pause(); select(i); });
    const text = document.createElement("span");
    text.textContent = String(c.seed);
    label.append(input, text);
    return label;
  }));
  const compare = $<HTMLSelectElement>("#compare");
  for (const c of data.cases) {
    const option = document.createElement("option");
    option.value = String(c.seed);
    option.textContent = `Seed ${c.seed}`;
    compare.append(option);
  }
  compare.addEventListener("change", () => {
    const i = indexOfSeed(Number(compare.value));
    compareIndex = compare.value && i >= 0 ? i : null;
    renderBench();
    savePrefs();
  });
}

function fillColumn(prefix: "a" | "b", c: SeedCase | null): void {
  const cells: [string, (s: SeedCase) => number][] = [["text", (s) => s.bias_text], ["code", (s) => s.bias_code], ["d", (s) => s.d],
    ["cft", (s) => s.closed_form_text], ["cfc", (s) => s.closed_form_code], ["dcf", (s) => s.d_closed_form]];
  for (const [key, get] of cells) {
    const cell = $(`#col-${prefix}-${key}`);
    cell.hidden = c === null;
    cell.textContent = c === null ? "" : fmt(get(c));
  }
  const head = $(`#col-${prefix}-head`);
  head.hidden = c === null;
  if (c) head.textContent = `Seed ${c.seed}`;
}

function buildLadder(): void {
  const ladder = $("#ladder");
  const max = Math.max(...data.cases.map((c) => c.d)) * 1.04;
  const pos = (x: number) => `${((x / max) * 100).toFixed(2)}%`;
  const { mean_d, ci95, tie_margin } = data.cohort;
  ladder.style.setProperty("--zero", pos(0));
  ladder.style.setProperty("--tie", pos(tie_margin));
  ladder.style.setProperty("--mean", pos(mean_d));
  ladder.style.setProperty("--lo", pos(ci95[0]));
  ladder.style.setProperty("--hi", pos(ci95[1]));
  // a percentage background position offsets the band by (1 - its width) times the value, so solve for the left edge
  const lo = ci95[0] / max, width = (ci95[1] - ci95[0]) / max;
  ladder.style.setProperty("--band-at", `${((lo / (1 - width)) * 100).toFixed(2)}%`);
  ladder.replaceChildren(...data.cases.map((c) => {
    const row = document.createElement("div");
    row.className = "ladder-row";
    row.dataset.seed = String(c.seed);
    const seed = document.createElement("span");
    seed.className = "ladder-seed";
    seed.textContent = String(c.seed);
    const track = document.createElement("span");
    track.className = "ladder-track";
    const dot = document.createElement("span");
    dot.className = "ladder-dot";
    dot.style.left = pos(c.d);
    track.append(dot);
    const value = document.createElement("span");
    value.className = "ladder-value";
    value.textContent = fmt(c.d);
    row.append(seed, track, value);
    return row;
  }));
  const item = (kind: string, label: string) => `<span class="key-item"><span class="key key-${kind}"></span>${label}</span>`;
  $("#ladder-summary").innerHTML = [item("dot", "selected seed"), item("ring", "compared seed"), item("zero", "0"),
    item("tie", `tie margin ${tie_margin.toFixed(2)}`), item("mean", `mean ${fmt(mean_d)}`),
    item("band", `95% interval ${fmt(ci95[0])} to ${fmt(ci95[1])}`)].join(" ");
}

function renderBench(): void {
  const a = caseAt(selected);
  const b = compareIndex === null ? null : caseAt(compareIndex);
  fillColumn("a", a);
  fillColumn("b", b);
  $("#evidence-caption").textContent = b ? `SIMPLE's bias, both targets: seed ${a.seed} beside seed ${b.seed}` : `SIMPLE's bias, both targets: seed ${a.seed}`;
  document.querySelectorAll<HTMLInputElement>("#seed-list input").forEach((input, i) => { input.checked = i === selected; });
  keepSeedInView();
  document.querySelectorAll<HTMLElement>(".ladder-row").forEach((row, i) => {
    row.classList.toggle("is-selected", i === selected);
    row.classList.toggle("is-compared", i === compareIndex && i !== selected);
  });
}

// On narrow screens the seed list is one scrolling row; scroll the row itself, never the page.
function keepSeedInView(): void {
  const row = $(".seed-scroll");
  if (row.scrollWidth <= row.clientWidth) return;
  const label = document.querySelectorAll<HTMLElement>("#seed-list .seed")[selected];
  row.scrollLeft = label.offsetLeft - (row.clientWidth - label.offsetWidth) / 2;
}

function select(i: number): void {
  selected = i;
  renderBench();
  savePrefs();
}

function savePrefs(): void {
  writePrefs(PREFS_KEY, { seed: caseAt(selected).seed, compare: compareIndex === null ? null : caseAt(compareIndex).seed });
}

function setupPlayback(): void {
  const play = $<HTMLButtonElement>("#play");
  const state = $("#playstate");
  const syncMotion = () => {
    if (reducedMotion.matches) playback?.pause();
    play.hidden = reducedMotion.matches;
  };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playback = new Playback(data.cases.length, 700, (i) => select(i), (s) => {
    const seed = caseAt(selected).seed;
    state.textContent = s === "playing" ? `Playing, now at seed ${seed}` : s === "paused" ? `Playback paused at seed ${seed}` : `Playback done at seed ${seed}`;
  });
  play.addEventListener("click", () => {
    if (selected >= data.cases.length - 1) playback!.jump(0);
    else playback!.jump(selected);
    playback!.play();
  });
  $("#pause").addEventListener("click", () => playback!.pause());
  $("#reset").addEventListener("click", () => playback!.reset());
}

function setupExport(): void {
  $("#export").addEventListener("click", () => {
    const shown = [caseAt(selected), ...(compareIndex === null || compareIndex === selected ? [] : [caseAt(compareIndex)])];
    const name = `simple-seeds-${shown.map((c) => c.seed).join("-")}.json`;
    downloadJson(name, { kind: "seed-evidence", cases: shown, source: data.source }, data, EXPORT_CLAIMS);
    $("#export-status").textContent = `Saved ${name}`;
  });
}

function setupSavedExampleAction(): void {
  $("#open-case").addEventListener("click", () => {
    playback?.pause();
    select(indexOfSeed(SAVED_SEED));
    const bench = $("#bench");
    bench.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
    bench.focus({ preventScroll: true });
  });
}

function revealReadingTarget(): void {
  let id: string;
  try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
  const target = document.getElementById(id);
  if (!target) return;
  let parent = target.closest("details");
  let opened = false;
  while (parent) {
    if (!parent.open) { parent.open = true; opened = true; }
    parent = parent.parentElement?.closest("details") ?? null;
  }
  if (opened) requestAnimationFrame(() => target.scrollIntoView({ block: "start" }));
}
window.addEventListener("hashchange", revealReadingTarget);

function render(loaded: StudyData): void {
  data = loaded;
  const prefs = readPrefs<Prefs>(PREFS_KEY, { seed: SAVED_SEED, compare: null });
  const start = indexOfSeed(Number(prefs.seed));
  selected = start >= 0 ? start : indexOfSeed(SAVED_SEED);
  const cmp = prefs.compare === null ? -1 : indexOfSeed(Number(prefs.compare));
  compareIndex = cmp >= 0 ? cmp : null;
  renderSavedExample();
  buildSeedList();
  buildLadder();
  if (compareIndex !== null) $<HTMLSelectElement>("#compare").value = String(caseAt(compareIndex).seed);
  renderBench();
  setupPlayback();
  setupExport();
  setupSavedExampleAction();
  revealReadingTarget();
}

let started = false;

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const loaded = await loadData();
    if (!started) { render(loaded); started = true; }
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
