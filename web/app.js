const state = {
  mode: "analyze",
  sequences: [],
  domains: [],
  lastReport: null,
  ntBooted: false,
  abortCtrl: null,
};

const els = {
  modeBtns: () => document.querySelectorAll(".mode-btn"),
  discoveryWorkspace: document.getElementById("discovery-workspace"),
  ntWorkspace: document.getElementById("nt-workspace"),
  analyzeControls: document.getElementById("analyze-controls"),
  compareControls: document.getElementById("compare-controls"),
  seqInput: document.getElementById("seq-input"),
  seqName: document.getElementById("seq-name"),
  seqStart: document.getElementById("seq-start"),
  domainSelect: document.getElementById("domain-select"),
  pills: document.getElementById("sequence-pills"),
  seqA: document.getElementById("seq-a-select"),
  seqB: document.getElementById("seq-b-select"),
  lengthSlider: document.getElementById("length-slider"),
  lengthValue: document.getElementById("length-value"),
  ratioSlider: document.getElementById("ratio-slider"),
  ratioValue: document.getElementById("ratio-value"),
  includeRefuted: document.getElementById("include-refuted"),
  runBtn: document.getElementById("run-btn"),
  exportBtn: document.getElementById("export-btn"),
  statusMsg: document.getElementById("status-msg"),
  statTarget: document.getElementById("stat-target"),
  statConfirmed: document.getElementById("stat-confirmed"),
  statRefuted: document.getElementById("stat-refuted"),
  statSplit: document.getElementById("stat-split"),
  chartContainer: document.getElementById("chart-container"),
  termPreview: document.getElementById("term-preview"),
  conjList: document.getElementById("conjecture-list"),
  legendB: document.getElementById("legend-b"),
  legendCe: document.getElementById("legend-ce"),
  ntPropSelect: document.getElementById("nt-prop-select"),
  ntPropMaxN: document.getElementById("nt-prop-max-n"),
  ntPropBtn: document.getElementById("nt-prop-btn"),
  ntPropOut: document.getElementById("nt-prop-output"),
  ntConvF: document.getElementById("nt-conv-f"),
  ntConvG: document.getElementById("nt-conv-g"),
  ntConvMaxN: document.getElementById("nt-conv-max-n"),
  ntConvBtn: document.getElementById("nt-conv-btn"),
  ntConvOut: document.getElementById("nt-conv-output"),
  ntModP: document.getElementById("nt-mod-p"),
  ntModA: document.getElementById("nt-mod-a"),
  ntModBtn: document.getElementById("nt-mod-btn"),
  ntModOut: document.getElementById("nt-mod-output"),
  ntCrtInput: document.getElementById("nt-crt-input"),
  ntCrtBtn: document.getElementById("nt-crt-btn"),
  ntCrtOut: document.getElementById("nt-crt-output"),
};

function setStatus(message, isError = false) {
  els.statusMsg.textContent = message;
  els.statusMsg.classList.toggle("error", isError);
}

function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function loadSequences() {
  try {
    const res = await fetch("/api/sequences");
    const data = await res.json();
    state.sequences = data.sequences || [];
    state.domains = data.domains || [{ id: "all", label: "All integers" }];
    renderSelectors();
  } catch (err) {
    setStatus(`Failed to load built-in sequences: ${err.message}`, true);
  }
}

function renderSelectors() {
  els.pills.innerHTML = "";
  els.seqA.innerHTML = "";
  els.seqB.innerHTML = "";
  els.domainSelect.innerHTML = "";
  els.ntPropSelect.innerHTML = "";
  els.ntConvF.innerHTML = "";
  els.ntConvG.innerHTML = "";

  for (const d of state.domains) {
    els.domainSelect.add(new Option(d.label, d.id));
  }

  for (const seq of state.sequences) {
    const pill = document.createElement("button");
    pill.type = "button";
    pill.className = "seq-pill";
    if (seq.id === els.seqInput.value.trim().toLowerCase()) {
      pill.classList.add("active");
    }
    pill.textContent = seq.id;
    pill.title = `${seq.description}\nPreview: ${seq.preview.join(", ")}`;
    pill.addEventListener("click", () => {
      els.seqInput.value = seq.id;
      els.seqName.value = "";
      els.seqStart.value = "";
      updateActivePill();
      runDiscovery();
    });
    els.pills.appendChild(pill);

    const label = `${seq.id} — ${seq.description}`;
    els.seqA.add(new Option(label, seq.id));
    els.seqB.add(new Option(label, seq.id));
    els.ntPropSelect.add(new Option(label, seq.id));
    els.ntConvF.add(new Option(seq.id, seq.id));
    els.ntConvG.add(new Option(seq.id, seq.id));
  }

  els.seqA.value = "carmichael";
  els.seqB.value = "totient";
  els.ntPropSelect.value = "totient";
  els.ntConvF.value = "totient";
  els.ntConvG.value = "one";
}

function updateActivePill() {
  const current = els.seqInput.value.trim().toLowerCase();
  document.querySelectorAll(".seq-pill").forEach((pill) => {
    pill.classList.toggle("active", pill.textContent === current);
  });
}

function setMode(mode) {
  state.mode = mode;
  els.modeBtns().forEach((btn) => {
    const active = btn.dataset.mode === mode;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-selected", String(active));
  });

  const isNT = mode === "nt";
  els.discoveryWorkspace.classList.toggle("hidden", isNT);
  els.ntWorkspace.classList.toggle("hidden", !isNT);

  if (isNT) {
    if (!state.ntBooted) {
      state.ntBooted = true;
      runNtProperties();
      runNtConvolution();
      runNtModular();
      runNtCrt();
    }
    return;
  }

  els.analyzeControls.classList.toggle("hidden", mode !== "analyze");
  els.compareControls.classList.toggle("hidden", mode !== "compare");
  runDiscovery();
}

async function runDiscovery() {
  const length = Number(els.lengthSlider.value);
  const trainRatio = Number(els.ratioSlider.value) / 100;
  const includeRefuted = els.includeRefuted.checked;

  if (state.abortCtrl) {
    state.abortCtrl.abort();
  }
  state.abortCtrl = new AbortController();
  const { signal } = state.abortCtrl;

  setStatus("Scanning number-theory patterns...");
  els.runBtn.disabled = true;

  try {
    let endpoint = "/api/analyze";
    let body = {
      input: els.seqInput.value.trim(),
      name: els.seqName.value.trim(),
      start_index: els.seqStart.value === "" ? null : Number(els.seqStart.value),
      domain: els.domainSelect.value,
      length,
      train_ratio: trainRatio,
      include_refuted: includeRefuted,
    };

    if (state.mode === "compare") {
      endpoint = "/api/compare";
      body = {
        seq_a: els.seqA.value,
        seq_b: els.seqB.value,
        length,
        train_ratio: trainRatio,
        include_refuted: includeRefuted,
      };
    }

    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Discovery failed");

    state.lastReport = data;
    renderReport(data);
    setStatus(`Done — ${data.conjectures.length} conjecture(s) evaluated.`);
  } catch (err) {
    if (err.name === "AbortError") return;
    setStatus(err.message, true);
  } finally {
    if (state.abortCtrl && state.abortCtrl.signal === signal) {
      els.runBtn.disabled = false;
    }
  }
}

function renderReport(report) {
  const confirmed = report.conjectures.filter((c) => c.status === "CONFIRMED");
  const refuted = report.conjectures.filter((c) => c.status === "REFUTED");
  const holdout = report.total_terms - report.train_terms;

  els.statTarget.textContent = report.target;
  els.statConfirmed.textContent = String(confirmed.length);
  els.statRefuted.textContent = String(refuted.length);
  els.statSplit.textContent = `${report.train_terms} / ${holdout}`;

  renderChart(report);
  renderConjectures(report.conjectures);

  if (report.seq_a && report.seq_b) {
    els.termPreview.textContent =
      `${report.seq_a.name}: [${report.seq_a.values.slice(0, 12).join(", ")}${report.seq_a.values.length > 12 ? ", ..." : ""}]  |  ` +
      `${report.seq_b.name}: [${report.seq_b.values.slice(0, 12).join(", ")}${report.seq_b.values.length > 12 ? ", ..." : ""}]`;
  } else {
    const vals = report.values || report.preview || [];
    els.termPreview.textContent = `${report.target}: [${vals.slice(0, 18).join(", ")}${vals.length > 18 ? ", ..." : ""}]`;
  }
}

function renderChart(report) {
  const indices = report.indices || [];
  const isCompare = Boolean(report.seq_a && report.seq_b);
  const seriesA = isCompare ? report.seq_a.values : (report.values || []);
  const seriesB = isCompare ? report.seq_b.values : null;

  els.legendB.classList.toggle("hidden", !isCompare);
  const counterSet = new Set(
    report.conjectures
      .filter((c) => c.status === "REFUTED" && c.counterexample_n !== null)
      .map((c) => c.counterexample_n)
  );
  els.legendCe.classList.toggle("hidden", counterSet.size === 0);

  if (!seriesA.length) {
    els.chartContainer.innerHTML = `<div class="empty-state">No sequence values to plot.</div>`;
    return;
  }

  const width = 760;
  const height = 215;
  const pad = { top: 18, right: 20, bottom: 26, left: 56 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const allVals = isCompare ? seriesA.concat(seriesB) : seriesA;
  let minY = Math.min(...allVals);
  let maxY = Math.max(...allVals);
  if (minY === maxY) {
    minY -= 1;
    maxY += 1;
  }

  const xPos = (i) =>
    seriesA.length === 1 ? pad.left + plotW / 2 : pad.left + (i / (seriesA.length - 1)) * plotW;
  const yPos = (v) => pad.top + plotH - ((v - minY) / (maxY - minY)) * plotH;

  const splitIdx = Math.min(report.train_terms, seriesA.length);
  const splitX =
    splitIdx <= 0
      ? pad.left
      : splitIdx >= seriesA.length
        ? pad.left + plotW
        : (xPos(splitIdx - 1) + xPos(splitIdx)) / 2;

  const pathFor = (vals) =>
    vals.map((v, i) => `${i === 0 ? "M" : "L"}${xPos(i).toFixed(1)},${yPos(v).toFixed(1)}`).join(" ");

  const formatTick = (v) => {
    if (Math.abs(v) >= 1e6) return v.toExponential(1);
    if (Math.abs(v) >= 1e3) return `${(v / 1e3).toFixed(1)}k`;
    return String(Math.round(v));
  };

  let ceCircles = "";
  for (let i = 0; i < seriesA.length; i++) {
    const nVal = indices[i] ?? i;
    if (counterSet.has(nVal)) {
      ceCircles += `<circle cx="${xPos(i).toFixed(1)}" cy="${yPos(seriesA[i]).toFixed(1)}" r="5.5" fill="#f87171" stroke="#0b1020" stroke-width="1.5"><title>Counterexample at n=${nVal}: ${seriesA[i]}</title></circle>`;
    }
  }

  const dotsA = seriesA
    .map(
      (v, i) =>
        `<circle cx="${xPos(i).toFixed(1)}" cy="${yPos(v).toFixed(1)}" r="2.8" fill="#60a5fa"><title>n=${indices[i] ?? i}: ${v}</title></circle>`
    )
    .join("");

  const lineB = seriesB
    ? `<path d="${pathFor(seriesB)}" fill="none" stroke="#c084fc" stroke-width="2.2" />` +
      seriesB
        .map(
          (v, i) =>
            `<circle cx="${xPos(i).toFixed(1)}" cy="${yPos(v).toFixed(1)}" r="2.6" fill="#c084fc"><title>${escapeHtml(report.seq_b.name)}(${indices[i] ?? i}) = ${v}</title></circle>`
        )
        .join("")
    : "";

  els.chartContainer.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}">
      <rect x="${splitX.toFixed(1)}" y="${pad.top}" width="${(pad.left + plotW - splitX).toFixed(1)}" height="${plotH}" fill="rgba(251,191,36,0.08)" />
      <line x1="${splitX.toFixed(1)}" y1="${pad.top}" x2="${splitX.toFixed(1)}" y2="${pad.top + plotH}" stroke="#fbbf24" stroke-dasharray="4 4" stroke-opacity="0.65" />
      <line x1="${pad.left}" y1="${pad.top + plotH}" x2="${pad.left + plotW}" y2="${pad.top + plotH}" stroke="#253256" />
      <line x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${pad.top + plotH}" stroke="#253256" />
      <text x="${pad.left - 8}" y="${pad.top + 8}" fill="#8fa0c7" font-size="11" text-anchor="end" font-family="monospace">${escapeHtml(formatTick(maxY))}</text>
      <text x="${pad.left - 8}" y="${pad.top + plotH}" fill="#8fa0c7" font-size="11" text-anchor="end" font-family="monospace">${escapeHtml(formatTick(minY))}</text>
      <text x="${pad.left}" y="${height - 6}" fill="#8fa0c7" font-size="11" font-family="monospace">n=${indices[0] ?? 0}</text>
      <text x="${pad.left + plotW}" y="${height - 6}" fill="#8fa0c7" font-size="11" text-anchor="end" font-family="monospace">n=${indices[indices.length - 1] ?? seriesA.length - 1}</text>
      <path d="${pathFor(seriesA)}" fill="none" stroke="#60a5fa" stroke-width="2.4" />
      ${lineB}
      ${dotsA}
      ${ceCircles}
    </svg>
  `;
}

function renderConjectures(conjectures) {
  if (!conjectures.length) {
    els.conjList.innerHTML = `<div class="empty-state">No conjectures matched within the current search space. Try increasing terms or switching domain.</div>`;
    return;
  }

  els.conjList.innerHTML = "";
  for (const c of conjectures) {
    const isRefuted = c.status !== "CONFIRMED";
    const evidence = isRefuted
      ? `Counterexample at n=${c.counterexample_n} (value=${c.counterexample_value})`
      : `Holdout verified: ${c.holdout_passed}/${c.holdout_total} · Train: ${c.train_passed}`;

    const item = document.createElement("article");
    item.className = `conjecture-item${isRefuted ? " refuted" : ""}`;
    item.innerHTML = `
      <div class="conj-top">
        <div class="badges">
          <span class="badge ${isRefuted ? "refuted" : "confirmed"}">${escapeHtml(c.status)}</span>
          <span class="badge category">${escapeHtml(c.category)}</span>
        </div>
        <div class="score-wrap">
          <div class="score-bar"><div class="score-fill${isRefuted ? " refuted" : ""}" style="width:${Math.max(4, Math.min(100, c.score))}%"></div></div>
          <span>${c.score.toFixed(1)}</span>
        </div>
      </div>
      <div class="formula-row">
        <code class="formula-text">${escapeHtml(c.statement)}</code>
        <button class="copy-btn" type="button">Copy</button>
      </div>
      <div class="conj-meta">
        <span>${escapeHtml(c.detail || "")}</span>
        <span>${escapeHtml(evidence)}</span>
      </div>
    `;

    item.querySelector(".copy-btn").addEventListener("click", async (ev) => {
      const btn = ev.currentTarget;
      try {
        await navigator.clipboard.writeText(c.statement);
        btn.textContent = "Copied";
        setTimeout(() => (btn.textContent = "Copy"), 1200);
      } catch {
        btn.textContent = "Failed";
      }
    });

    els.conjList.appendChild(item);
  }
}

/* Number Theory Lab */
async function postJson(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

async function runNtProperties() {
  try {
    const data = await postJson("/api/number-theory/properties", {
      name: els.ntPropSelect.value,
      max_n: Number(els.ntPropMaxN.value || 36),
    });
    const rows = data.properties
      .map((p) => {
        const ce = p.counterexample
          ? ` (fails at m=${p.counterexample.m}, n=${p.counterexample.n})`
          : ` (${p.tested_pairs} pairs)`;
        return `<div class="nt-row">
          <div><strong class="mono">${escapeHtml(p.label)}</strong><div class="muted">${escapeHtml(p.rule)}${escapeHtml(ce)}</div></div>
          <span class="badge ${p.holds ? "confirmed" : "refuted"}">${p.holds ? "YES" : "NO"}</span>
        </div>`;
      })
      .join("");
    const findings = data.findings.map((f) => `<div class="nt-match">${escapeHtml(f)}</div>`).join("");
    els.ntPropOut.innerHTML = `<div class="muted mono">f(1..16) = [${data.preview.join(", ")}]</div>${rows}${findings}`;
  } catch (err) {
    els.ntPropOut.innerHTML = `<div class="nt-error">${escapeHtml(err.message)}</div>`;
  }
}

async function runNtConvolution() {
  try {
    const data = await postJson("/api/number-theory/convolution", {
      f: els.ntConvF.value,
      g: els.ntConvG.value,
      max_n: Number(els.ntConvMaxN.value || 24),
    });
    const matches = data.matches.length
      ? data.matches.map((m) => `<div class="nt-match">Identity discovered: ${escapeHtml(m)}</div>`).join("")
      : `<div class="muted">No exact match among built-in sequences.</div>`;
    els.ntConvOut.innerHTML = `
      <div class="muted mono">${escapeHtml(data.formula)}</div>
      <div class="nt-row"><code class="mono">[${data.values.join(", ")}]</code></div>
      ${matches}
    `;
  } catch (err) {
    els.ntConvOut.innerHTML = `<div class="nt-error">${escapeHtml(err.message)}</div>`;
  }
}

async function runNtModular() {
  try {
    const data = await postJson("/api/number-theory/modular", {
      p: Number(els.ntModP.value),
      a: Number(els.ntModA.value),
    });
    const chips = data.legendre_table
      .map(
        (r) =>
          `<span class="qr-chip ${r.is_qr ? "qr" : "nqr"}" title="a^((p-1)/2) mod p = ${r.euler_power}">(${r.a}/${data.p}) = ${r.legendre > 0 ? "+1" : r.legendre}</span>`
      )
      .join("");
    const theorems = data.theorems
      .map(
        (t) => `<div class="nt-row">
          <div><strong>${escapeHtml(t.name)}</strong><div class="muted mono">${escapeHtml(t.statement)} — ${escapeHtml(t.detail)}</div></div>
          <span class="badge ${t.holds ? "confirmed" : "refuted"}">${t.holds ? "OK" : "FAIL"}</span>
        </div>`
      )
      .join("");
    const pseudo = data.smallest_pseudoprime
      ? `Smallest Fermat pseudoprime to base ${data.a}: <strong>${data.smallest_pseudoprime}</strong> · Carmichael example: <strong>${data.carmichael_example}</strong>`
      : `No Fermat pseudoprime found below 10,000 for base ${data.a}.`;
    els.ntModOut.innerHTML = `
      <div class="muted">Quadratic residues mod ${data.p}: <code class="mono">[${data.quadratic_residues.join(", ")}]</code></div>
      <div class="legendre-grid">${chips}</div>
      ${theorems}
      <div class="muted">${pseudo}</div>
    `;
  } catch (err) {
    els.ntModOut.innerHTML = `<div class="nt-error">${escapeHtml(err.message)}</div>`;
  }
}

async function runNtCrt() {
  try {
    const data = await postJson("/api/number-theory/crt", {
      congruences: els.ntCrtInput.value,
    });
    if (!data.solvable) {
      els.ntCrtOut.innerHTML = `<div class="nt-error">${escapeHtml(data.error)}</div>`;
      return;
    }
    const steps = data.steps.map((s) => `<div class="muted mono">${escapeHtml(s)}</div>`).join("");
    els.ntCrtOut.innerHTML = `<div class="nt-match">${escapeHtml(data.formatted)}</div>${steps}`;
  } catch (err) {
    els.ntCrtOut.innerHTML = `<div class="nt-error">${escapeHtml(err.message)}</div>`;
  }
}

function exportJson() {
  if (!state.lastReport) {
    setStatus("Run discovery before exporting JSON.", true);
    return;
  }
  const blob = new Blob([JSON.stringify(state.lastReport, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  const slug = String(state.lastReport.target || "report").replace(/[^a-z0-9_-]+/gi, "_");
  a.href = url;
  a.download = `conjecture_${slug}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

// Event bindings
els.modeBtns().forEach((btn) => btn.addEventListener("click", () => setMode(btn.dataset.mode)));
els.seqInput.addEventListener("input", updateActivePill);
els.domainSelect.addEventListener("change", runDiscovery);
els.lengthSlider.addEventListener("input", () => {
  els.lengthValue.textContent = els.lengthSlider.value;
});
els.ratioSlider.addEventListener("input", () => {
  els.ratioValue.textContent = `${els.ratioSlider.value}% train`;
});
els.includeRefuted.addEventListener("change", runDiscovery);
els.runBtn.addEventListener("click", runDiscovery);
els.exportBtn.addEventListener("click", exportJson);

els.ntPropBtn.addEventListener("click", runNtProperties);
els.ntConvBtn.addEventListener("click", runNtConvolution);
els.ntModBtn.addEventListener("click", runNtModular);
els.ntCrtBtn.addEventListener("click", runNtCrt);

// Boot
loadSequences().then(runDiscovery);
