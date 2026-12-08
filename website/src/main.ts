import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Arm = "entity_only" | "with_rp";
type Side = "rp" | "control" | "tie";
interface Case { i: number; head: string; relation: string; inverse: boolean; answer: string; ranks: Record<Arm, number[]>; favours: Side }
interface Site extends StudyData { seed_mrr: Record<Arm, number[]>; counts: Record<Side, number>; cases: Case[] }

const PREFS_KEY = "umls-rp-tray";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function claimValue(data: StudyData, id: string, value: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c || !c.display_values.includes(value)) throw new Error(`value ${value} not backed by ${id}`);
  return value;
}

const meanRR = (ranks: number[]) => ranks.reduce((s, r) => s + 1 / r, 0) / ranks.length;
const sideText: Record<Side, string> = { rp: "favours relation prediction", control: "favours the entity-only control", tie: "tied between arms" };
const SEED_NAMES = ["First seed", "Second seed", "Third seed"];

function rung(rank: number): number {
  return rank >= 10 ? 100 : ((rank - 1) / 9) * 90;
}

function chart(data: Site): string {
  const v = (id: string, x: string) => claimValue(data, id, x);
  const lo = 0.945, hi = 0.975, w = 560, padL = 132, padR = 24;
  const x = (m: number) => padL + ((m - lo) / (hi - lo)) * (w - padL - padR);
  const rows: [string, Arm, string, string][] = [
    ["Entity only", "entity_only", "var(--ctl)", v("C5", "0.960")],
    ["With relation prediction", "with_rp", "var(--acc)", v("C5", "0.971")],
  ];
  const ticks = [0.95, 0.96, 0.97];
  let svg = `<svg viewBox="0 0 ${w} 170" role="img" aria-labelledby="chart-title chart-desc" class="dotstrip">`;
  svg += `<title id="chart-title">Test MRR per seed in our matched setting, with the paper's reported values</title>`;
  svg += `<desc id="chart-desc">Entity only: ${data.seed_mrr.entity_only.map((m) => v("C3", m.toFixed(3))).join(", ")}; paper reports ${v("C5", "0.960")}. With relation prediction: ${data.seed_mrr.with_rp.map((m) => v("C3", m.toFixed(3))).join(", ")}; paper reports ${v("C5", "0.971")}.</desc>`;
  for (const t of ticks) svg += `<line x1="${x(t)}" x2="${x(t)}" y1="16" y2="128" class="grid"/><text x="${x(t)}" y="148" class="tick">${t.toFixed(2)}</text>`;
  rows.forEach(([label, arm, color, paper], k) => {
    const y = 44 + k * 56;
    svg += `<text x="0" y="${y + 4}" class="rowlabel">${label}</text>`;
    svg += `<circle cx="${x(Number(paper))}" cy="${y}" r="8" fill="none" stroke="${color}" stroke-width="2"/>`;
    data.seed_mrr[arm].forEach((m, s) => { svg += `<circle cx="${x(m)}" cy="${y + (s - 1) * 9}" r="5" fill="${color}"/>`; });
  });
  return svg + `</svg>`;
}

function render(data: Site): void {
  const v = (id: string, x: string) => claimValue(data, id, x);
  app.innerHTML = `
<section class="hero" aria-labelledby="question">
  <div class="hero-text">
    <p class="kicker">AKBC 2021 paper, rechecked on the UMLS benchmark</p>
    <h1 id="question">Does adding a relation-prediction term help a ComplEx model rank the right UMLS concept?</h1>
    <div class="slip">
      <h2>Paper's setting: learning rate tuned per arm, batch ${v("C5", "10")}, up to ${v("C5", "400")} epochs</h2>
      <p>The paper reports that the extra term raises UMLS filtered test MRR by <strong>${v("C5", "+0.011")}</strong>: ${v("C5", "0.971")} with relation prediction against ${v("C5", "0.960")} without.</p>
    </div>
    <div class="slip">
      <h2>Our control in a matched setting: learning rate ${v("C5", "0.1")}, batch ${v("C5", "100")}, ${v("C5", "100")} epochs</h2>
      <p>The entity-only control reached a mean test MRR of <strong>${v("C3", "0.9555")}</strong> over ${v("C1", "1,322")} test queries and ${v("C1", "3")} seeds. How the relation-prediction arm did in this setting is in <a href="#study">our study</a>.</p>
    </div>
  </div>
  <aside class="tray slip" aria-labelledby="tray-title">
    <h2 id="tray-title">Query tray: one real test query, both arms, ${v("C1", "3")} seeds</h2>
    <fieldset class="filters">
      <legend>Show queries that</legend>
      <label><input type="radio" name="side" value="control"> favour the control (${v("C2", "110")})</label>
      <label><input type="radio" name="side" value="rp"> favour relation prediction (${v("C2", "59")})</label>
      <label><input type="radio" name="side" value="tie"> are tied</label>
    </fieldset>
    <label for="case" class="field-label">Query</label>
    <select id="case"></select>
    <div id="specimen" aria-live="polite"></div>
    <div class="actions">
      <button id="play" type="button">Step through seeds</button>
      <button id="pause" type="button">Pause</button>
      <span id="playstate" class="muted">paused</span>
    </div>
    <button id="export" type="button" class="primary">Save case card (JSON)</button>
    <p class="muted small">The card carries the data hash and claim ids; <code>tools/check_export.py</code> checks it against the shipped data.</p>
  </aside>
</section>

<section aria-labelledby="paper">
  <h2 id="paper">The paper</h2>
  <p>Chen, Minervini, Riedel and Stenetorp (AKBC 2021) ask whether a link predictor learns better entity representations if, during training, it also has to guess the relation between two known entities.</p>
  <h3>Method in plain terms</h3>
  <p>A knowledge graph is a set of facts such as <code>steroid interacts_with eicosanoid</code>. The usual training hides the last concept and asks the model to pick it out of every concept. The paper adds a second question on the same fact: hide the relation and pick it out of every relation. The two losses are summed with a weight, so the model is trained on both questions at once.</p>
  <h3>What we reproduced, and how close it came</h3>
  <p>We wrote our own ComplEx with the relation-prediction term and trained both arms in our matched setting. The control reached ${v("C3", "0.9555")} against the paper's ${v("C5", "0.960")}; the relation-prediction arm reached ${v("C3", "0.9479")} against the paper's ${v("C5", "0.971")}. The control is close to the paper; the relation-prediction arm is not, and the paper's ordering did not appear.</p>
</section>

<section id="study" aria-labelledby="study-title">
  <h2 id="study-title">Our study, matched setting: both arms at learning rate ${v("C5", "0.1")}, batch ${v("C5", "100")}, ${v("C5", "100")} epochs</h2>
  <p>The extension holds every setting equal between arms, so the only difference is the extra term. The paper instead used learning rate ${v("C5", "0.01")} for relation prediction and ${v("C5", "0.10")} for the control, at batch ${v("C5", "10")} for up to ${v("C5", "400")} epochs. The two results come from different setups.</p>
  <ul class="facts">
    <li>Relation prediction changed filtered test MRR by <strong>${v("C1", "-0.0076")}</strong> on average over ${v("C1", "1,322")} queries and ${v("C1", "3")} seeds (${v("C1", "95")}% CI ${v("C1", "-0.0123")} to ${v("C1", "-0.0028")}).</li>
    <li>${v("C2", "169")} of ${v("C2", "1,322")} queries differ between arms: ${v("C2", "59")} favour relation prediction, ${v("C2", "110")} favour the control.</li>
    <li>Mean Hits@${v("C4", "1")}: ${v("C4", "0.922")} for the control, ${v("C4", "0.908")} with relation prediction.</li>
    <li>The extra term was active: relation-prediction MRR was ${v("C6", "0.530")} with it and ${v("C6", "0.432")} without.</li>
  </ul>
  <figure class="slip chart">
    <figcaption><h3>Test MRR per seed: our matched setting (filled dots) and the paper's setting (rings)</h3></figcaption>
    <div class="scroll-region" role="region" aria-label="Test MRR chart" tabindex="0">${chart(data)}</div>
    <p class="muted small">Filled dots: our ${v("C1", "3")} seeds per arm. Rings: the paper's reported values. Slate is the control, madder is relation prediction.</p>
  </figure>
  <p>What this does not show: whether the paper's own configuration fails. That pair was not run.</p>
</section>

<section aria-labelledby="more">
  <h2 id="more">Details</h2>
  <details><summary>Methods and limits</summary>
    <p>One dataset (UMLS), one model (ComplEx), one weight on the extra term, one shared learning rate. Each test fact is asked in both directions, as in the paper's MRR, so the ${v("C1", "1,322")} queries are not independent. Our model is an independent reimplementation; the authors' code was read but not run.</p></details>
  <details><summary>Evidence and checks</summary>
    <p>The first validation failed ${v("C7", "2")} of ${v("C7", "73")} checks: a float residue on one exactly tied query counted ${v("C7", "170")} discordant queries instead of ${v("C7", "169")}. After an amendment that counts on exact fractions, the second validation passed ${v("C7", "73")} of ${v("C7", "73")} checks and rejected ${v("C7", "9")} of ${v("C7", "9")} planted corruptions. A clean rerun reproduced all ${v("C8", "7,932")} test ranks across the ${v("C8", "6")} arm and seed trainings exactly.</p></details>
  <details><summary>Not run</summary>
    <p>The paper's own configuration pair (batch ${v("C9", "10")}, up to ${v("C9", "400")} epochs, learning rate tuned per arm) was not run.</p></details>
  <details><summary>Sources and licenses</summary>
    <p>Paper: arXiv 2110.02834v1. UMLS splits: the villmow/datasets_knowledge_embedding copy, MIT license. The authors' code is CC BY-NC 4.0 and none of it is copied here. Design audit after Unslop by Damir Sokolovsky, CC BY 4.0. Query names on this page are UMLS semantic types; no model-generated or scraped text is shown, so nothing needed redaction.</p></details>
</section>`;
  wireTray(data);
}

function wireTray(data: Site): void {
  const select = app.querySelector<HTMLSelectElement>("#case")!;
  const specimen = app.querySelector<HTMLElement>("#specimen")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const byIndex = new Map(data.cases.map((c) => [c.i, c]));
  const gap = (c: Case) => meanRR(c.ranks.entity_only) - meanRR(c.ranks.with_rp);
  const defaultCase = data.cases.filter((c) => c.favours === "control").sort((a, b) => gap(b) - gap(a))[0];
  const prefs = readPrefs(PREFS_KEY, { side: "control" as Side, i: defaultCase.i });
  if (!["rp", "control", "tie"].includes(prefs.side)) prefs.side = "control";
  let current: Case = byIndex.get(Number(prefs.i)) ?? defaultCase;
  if (current.favours !== prefs.side) prefs.side = current.favours;
  let shown = 3;

  const label = (c: Case) => c.inverse ? `? ${c.relation} ${c.head}` : `${c.head} ${c.relation} ?`;
  function fillSelect(side: Side): void {
    const list = data.cases.filter((c) => c.favours === side);
    select.innerHTML = list.map((c) => `<option value="${c.i}">${esc(label(c))}</option>`).join("");
    if (!list.some((c) => c.i === current.i)) current = list[0];
    select.value = String(current.i);
  }
  function draw(): void {
    const c = current;
    const rows = [0, 1, 2].map((s) => {
      const hidden = s >= shown ? " hidden" : "";
      return `<li class="rungrow"${hidden}><span class="seed">${SEED_NAMES[s]}</span>
        <span class="ladder" aria-hidden="true"><span class="dot ctl" style="left:${rung(c.ranks.entity_only[s])}%"></span><span class="dot acc" style="left:${rung(c.ranks.with_rp[s])}%"></span></span>
        <span class="ranks">control rank <b>${c.ranks.entity_only[s]}</b>, relation prediction rank <b>${c.ranks.with_rp[s]}</b></span></li>`;
    }).join("");
    const question = c.inverse ? `which concept has <code>${esc(c.relation)}</code> pointing to <code>${esc(c.head)}</code>?` : `<code>${esc(c.head)}</code> <code>${esc(c.relation)}</code> which concept?`;
    specimen.innerHTML = `<p class="query">Asked: ${question}</p>
      <p class="answer">Hidden answer: <code>${esc(c.answer)}</code></p>
      <div class="scale" aria-hidden="true"><span>rank 1</span><span>rank 10 or worse</span></div>
      <ol class="rungs">${rows}</ol>
      <p class="verdict" id="result">Mean reciprocal rank over the seeds: control ${meanRR(c.ranks.entity_only).toFixed(3)}, relation prediction ${meanRR(c.ranks.with_rp).toFixed(3)}. This query ${sideText[c.favours]}.</p>`;
  }
  function save(): void { writePrefs(PREFS_KEY, { side: current.favours, i: current.i }); }

  for (const r of app.querySelectorAll<HTMLInputElement>('input[name="side"]')) {
    r.checked = r.value === prefs.side;
    r.addEventListener("change", () => { fillSelect(r.value as Side); shown = 3; draw(); save(); });
  }
  select.addEventListener("change", () => { current = byIndex.get(Number(select.value))!; shown = 3; draw(); save(); });
  fillSelect(prefs.side);
  draw();

  const playback = new Playback(4, 900, (i) => { shown = i; draw(); }, (st) => { playState.textContent = st; });
  playBtn.addEventListener("click", () => { playback.reset(); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; if (reducedMotion.matches) { shown = 3; draw(); } };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  app.querySelector("#export")!.addEventListener("click", () => {
    const c = current;
    downloadJson(`umls-case-card-${c.i}.json`, { kind: "umls-case-card", case: c }, data, ["C1", "C2", "C3"]);
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Site;
    if (!Array.isArray(data.cases) || !data.seed_mrr) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
