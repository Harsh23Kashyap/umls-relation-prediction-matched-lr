(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))n(r);new MutationObserver(r=>{for(const c of r)if(c.type==="childList")for(const d of c.addedNodes)d.tagName==="LINK"&&d.rel==="modulepreload"&&n(d)}).observe(document,{childList:!0,subtree:!0});function i(r){const c={};return r.integrity&&(c.integrity=r.integrity),r.referrerPolicy&&(c.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?c.credentials="include":r.crossOrigin==="anonymous"?c.credentials="omit":c.credentials="same-origin",c}function n(r){if(r.ep)return;r.ep=!0;const c=i(r);fetch(r.href,c)}})();async function E(){const s=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!s.ok)throw new Error(`HTTP ${s.status}`);const e=await s.json();if(e.schema!==1||!Array.isArray(e.claims))throw new Error("unexpected data shape");return e}function A(s,e){try{const i=localStorage.getItem(s);if(!i)return e;const n=JSON.parse(i);return typeof n=="object"&&n!==null?{...e,...n}:e}catch{return e}}function O(s,e){try{localStorage.setItem(s,JSON.stringify(e))}catch{}}const C=window.matchMedia("(prefers-reduced-motion: reduce)");class j{constructor(e,i,n,r){this.steps=e,this.intervalMs=i,this.onStep=n,this.onState=r,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(C.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(e){this.step=Math.max(0,Math.min(e,this.steps-1)),this.onStep(this.step)}stop(e){window.clearInterval(this.timer),this.timer=void 0,this.onState(e)}}function N(s,e,i,n){const r={schema:1,package_version:i.package_version,data_sha256:i.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...e},c=new Blob([JSON.stringify(r,null,1)],{type:"application/json"}),d=document.createElement("a");d.href=URL.createObjectURL(c),d.download=s,d.click(),URL.revokeObjectURL(d.href)}const L="umls-rp-tray",m=document.querySelector("#status"),R=document.querySelector("#error"),l=document.querySelector("#app"),v=s=>s.replace(/[&<>"]/g,e=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[e]);function q(s,e,i){const n=s.claims.find(r=>r.id===e);if(!n||!n.display_values.includes(i))throw new Error(`value ${i} not backed by ${e}`);return i}const M=s=>s.reduce((e,i)=>e+1/i,0)/s.length,U={rp:"favours relation prediction",control:"favours the entity-only control",tie:"tied between arms"},P=["First seed","Second seed","Third seed"];function T(s){return s>=10?100:(s-1)/9*90}function I(s){const e=(a,w)=>q(s,a,w),h=a=>132+(a-.945)/.030000000000000027*404,S=[["Entity only","entity_only","var(--ctl)",e("C5","0.960")],["With relation prediction","with_rp","var(--acc)",e("C5","0.971")]],p=[.95,.96,.97];let o='<svg viewBox="0 0 560 170" role="img" aria-labelledby="chart-title chart-desc" class="dotstrip">';o+=`<title id="chart-title">Test MRR per seed in our matched setting, with the paper's reported values</title>`,o+=`<desc id="chart-desc">Entity only: ${s.seed_mrr.entity_only.map(a=>e("C3",a.toFixed(3))).join(", ")}; paper reports ${e("C5","0.960")}. With relation prediction: ${s.seed_mrr.with_rp.map(a=>e("C3",a.toFixed(3))).join(", ")}; paper reports ${e("C5","0.971")}.</desc>`;for(const a of p)o+=`<line x1="${h(a)}" x2="${h(a)}" y1="16" y2="128" class="grid"/><text x="${h(a)}" y="148" class="tick">${a.toFixed(2)}</text>`;return S.forEach(([a,w,b,f],k)=>{const y=44+k*56;o+=`<text x="0" y="${y+4}" class="rowlabel">${a}</text>`,o+=`<circle cx="${h(Number(f))}" cy="${y}" r="8" fill="none" stroke="${b}" stroke-width="2"/>`,s.seed_mrr[w].forEach((x,t)=>{o+=`<circle cx="${h(x)}" cy="${y+(t-1)*9}" r="5" fill="${b}"/>`})}),o+"</svg>"}function B(s){const e=(i,n)=>q(s,i,n);l.innerHTML=`
<section class="hero" aria-labelledby="question">
  <div class="hero-text">
    <p class="kicker">AKBC 2021 paper, rechecked on the UMLS benchmark</p>
    <h1 id="question">Does adding a relation-prediction term help a ComplEx model rank the right UMLS concept?</h1>
    <div class="slip">
      <h2>Paper's setting: learning rate tuned per arm, batch ${e("C5","10")}, up to ${e("C5","400")} epochs</h2>
      <p>The paper reports that the extra term raises UMLS filtered test MRR by <strong>${e("C5","+0.011")}</strong>: ${e("C5","0.971")} with relation prediction against ${e("C5","0.960")} without.</p>
    </div>
    <div class="slip">
      <h2>Our control in a matched setting: learning rate ${e("C5","0.1")}, batch ${e("C5","100")}, ${e("C5","100")} epochs</h2>
      <p>The entity-only control reached a mean test MRR of <strong>${e("C3","0.9555")}</strong> over ${e("C1","1,322")} test queries and ${e("C1","3")} seeds. How the relation-prediction arm did in this setting is in <a href="#study">our study</a>.</p>
    </div>
  </div>
  <aside class="tray slip" aria-labelledby="tray-title">
    <h2 id="tray-title">Query tray: one real test query, both arms, ${e("C1","3")} seeds</h2>
    <fieldset class="filters">
      <legend>Show queries that</legend>
      <label><input type="radio" name="side" value="control"> favour the control (${e("C2","110")})</label>
      <label><input type="radio" name="side" value="rp"> favour relation prediction (${e("C2","59")})</label>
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
  <p>We wrote our own ComplEx with the relation-prediction term and trained both arms in our matched setting. The control reached ${e("C3","0.9555")} against the paper's ${e("C5","0.960")}; the relation-prediction arm reached ${e("C3","0.9479")} against the paper's ${e("C5","0.971")}. The control is close to the paper; the relation-prediction arm is not, and the paper's ordering did not appear.</p>
</section>

<section id="study" aria-labelledby="study-title">
  <h2 id="study-title">Our study, matched setting: both arms at learning rate ${e("C5","0.1")}, batch ${e("C5","100")}, ${e("C5","100")} epochs</h2>
  <p>The extension holds every setting equal between arms, so the only difference is the extra term. The paper instead used learning rate ${e("C5","0.01")} for relation prediction and ${e("C5","0.10")} for the control, at batch ${e("C5","10")} for up to ${e("C5","400")} epochs. The two results come from different setups.</p>
  <ul class="facts">
    <li>Relation prediction changed filtered test MRR by <strong>${e("C1","-0.0076")}</strong> on average over ${e("C1","1,322")} queries and ${e("C1","3")} seeds (${e("C1","95")}% CI ${e("C1","-0.0123")} to ${e("C1","-0.0028")}).</li>
    <li>${e("C2","169")} of ${e("C2","1,322")} queries differ between arms: ${e("C2","59")} favour relation prediction, ${e("C2","110")} favour the control.</li>
    <li>Mean Hits@${e("C4","1")}: ${e("C4","0.922")} for the control, ${e("C4","0.908")} with relation prediction.</li>
    <li>The extra term was active: relation-prediction MRR was ${e("C6","0.530")} with it and ${e("C6","0.432")} without.</li>
  </ul>
  <figure class="slip chart">
    <figcaption><h3>Test MRR per seed: our matched setting (filled dots) and the paper's setting (rings)</h3></figcaption>
    <div class="scroll-region" role="region" aria-label="Test MRR chart" tabindex="0">${I(s)}</div>
    <p class="muted small">Filled dots: our ${e("C1","3")} seeds per arm. Rings: the paper's reported values. Slate is the control, madder is relation prediction.</p>
  </figure>
  <p>What this does not show: whether the paper's own configuration fails. That pair was not run.</p>
</section>

<section aria-labelledby="more">
  <h2 id="more">Details</h2>
  <details><summary>Methods and limits</summary>
    <p>One dataset (UMLS), one model (ComplEx), one weight on the extra term, one shared learning rate. Each test fact is asked in both directions, as in the paper's MRR, so the ${e("C1","1,322")} queries are not independent. Our model is an independent reimplementation; the authors' code was read but not run.</p></details>
  <details><summary>Evidence and checks</summary>
    <p>The first validation failed ${e("C7","2")} of ${e("C7","73")} checks: a float residue on one exactly tied query counted ${e("C7","170")} discordant queries instead of ${e("C7","169")}. After an amendment that counts on exact fractions, the second validation passed ${e("C7","73")} of ${e("C7","73")} checks and rejected ${e("C7","9")} of ${e("C7","9")} planted corruptions. A clean rerun reproduced all ${e("C8","7,932")} test ranks across the ${e("C8","6")} arm and seed trainings exactly.</p></details>
  <details><summary>Not run</summary>
    <p>The paper's own configuration pair (batch ${e("C9","10")}, up to ${e("C9","400")} epochs, learning rate tuned per arm) was not run.</p></details>
  <details><summary>Sources and licenses</summary>
    <p>Paper: arXiv 2110.02834v1. UMLS splits: the villmow/datasets_knowledge_embedding copy, MIT license. The authors' code is CC BY-NC 4.0 and none of it is copied here. Design audit after Unslop by Damir Sokolovsky, CC BY 4.0. Query names on this page are UMLS semantic types; no model-generated or scraped text is shown, so nothing needed redaction.</p></details>
</section>`,F(s)}function F(s){const e=l.querySelector("#case"),i=l.querySelector("#specimen"),n=l.querySelector("#playstate"),r=l.querySelector("#play"),c=l.querySelector("#pause"),d=new Map(s.cases.map(t=>[t.i,t])),h=t=>M(t.ranks.entity_only)-M(t.ranks.with_rp),S=s.cases.filter(t=>t.favours==="control").sort((t,$)=>h($)-h(t))[0],p=A(L,{side:"control",i:S.i});["rp","control","tie"].includes(p.side)||(p.side="control");let o=d.get(Number(p.i))??S;o.favours!==p.side&&(p.side=o.favours);let a=3;const w=t=>t.inverse?`? ${t.relation} ${t.head}`:`${t.head} ${t.relation} ?`;function b(t){const $=s.cases.filter(u=>u.favours===t);e.innerHTML=$.map(u=>`<option value="${u.i}">${v(w(u))}</option>`).join(""),$.some(u=>u.i===o.i)||(o=$[0]),e.value=String(o.i)}function f(){const t=o,$=[0,1,2].map(g=>`<li class="rungrow"${g>=a?" hidden":""}><span class="seed">${P[g]}</span>
        <span class="ladder" aria-hidden="true"><span class="dot ctl" style="left:${T(t.ranks.entity_only[g])}%"></span><span class="dot acc" style="left:${T(t.ranks.with_rp[g])}%"></span></span>
        <span class="ranks">control rank <b>${t.ranks.entity_only[g]}</b>, relation prediction rank <b>${t.ranks.with_rp[g]}</b></span></li>`).join(""),u=t.inverse?`which concept has <code>${v(t.relation)}</code> pointing to <code>${v(t.head)}</code>?`:`<code>${v(t.head)}</code> <code>${v(t.relation)}</code> which concept?`;i.innerHTML=`<p class="query">Asked: ${u}</p>
      <p class="answer">Hidden answer: <code>${v(t.answer)}</code></p>
      <div class="scale" aria-hidden="true"><span>rank 1</span><span>rank 10 or worse</span></div>
      <ol class="rungs">${$}</ol>
      <p class="verdict" id="result">Mean reciprocal rank over the seeds: control ${M(t.ranks.entity_only).toFixed(3)}, relation prediction ${M(t.ranks.with_rp).toFixed(3)}. This query ${U[t.favours]}.</p>`}function k(){O(L,{side:o.favours,i:o.i})}for(const t of l.querySelectorAll('input[name="side"]'))t.checked=t.value===p.side,t.addEventListener("change",()=>{b(t.value),a=3,f(),k()});e.addEventListener("change",()=>{o=d.get(Number(e.value)),a=3,f(),k()}),b(p.side),f();const y=new j(4,900,t=>{a=t,f()},t=>{n.textContent=t});r.addEventListener("click",()=>{y.reset(),y.play()}),c.addEventListener("click",()=>y.pause());const x=()=>{r.hidden=C.matches,c.hidden=C.matches,C.matches&&(a=3,f())};C.addEventListener("change",x),x(),l.querySelector("#export").addEventListener("click",()=>{const t=o;N(`umls-case-card-${t.i}.json`,{kind:"umls-case-card",case:t},s,["C1","C2","C3"])})}async function _(){m.setAttribute("aria-busy","true"),m.textContent="Loading saved results",m.hidden=!1,R.hidden=!0;try{const s=await E();if(!Array.isArray(s.cases)||!s.seed_mrr)throw new Error("unexpected data shape");B(s),l.hidden=!1,l.setAttribute("data-ready",""),m.setAttribute("aria-busy","false"),m.textContent="Saved results loaded",m.hidden=!0}catch{m.setAttribute("aria-busy","false"),m.textContent="",R.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{_()});_();
