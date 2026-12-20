const state = {
  mode: "analyze",
  sequences: [],
  domains: [],
  lastReport: null,
  activeFilter: "all",
  chartScale: "linear",
  showTable: false,
  ntBooted: false,
  abortCtrl: null,
  toastTimer: null,
};

const EXAMPLE_PRESETS = {
  totient: { mode: "analyze", input: "totient", name: "", start: "", domain: "all", length: 30 },
  "phi-primes": { mode: "analyze", input: "totient", name: "phi", start: "", domain: "primes", length: 40 },
  divisors: { mode: "analyze", input: "divisors", name: "d", start: "", domain: "all", length: 36 },
  fibonacci: {
    mode: "analyze",
    input: "0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233",
    name: "F",
    start: "0",
    domain: "all",
    length: 30,
  },
  mersenne: {
    mode: "analyze",
    input: "0, 1, 3, 7, 15, 31, 63, 127, 255, 511, 1023, 2047",
    name: "M",
    start: "0",
    domain: "all",
    length: 30,
  },
  fermat: { mode: "analyze", input: "fermat", name: "F", start: "", domain: "all", length: 8 },
  "compare-carmichael": { mode: "compare", seqA: "carmichael", seqB: "totient", length: 30 },
};

const CRT_PRESETS = {
  classic: "2 mod 3\n3 mod 5\n2 mod 7",
  noncoprime: "x ≡ 2 (mod 6)\nx ≡ 5 (mod 9)",
  conflict: "1 mod 4\n2 mod 6",
};

const CATEGORY_CLASS = {
  multiplicative: "cat-purple",
  additive: "cat-purple",
  generating_fn: "cat-cyan",
  recurrence: "cat-cyan",
  prime_law: "cat-amber",
  parity: "cat-amber",
  divisibility: "cat-purple",
};

const els = {
  root: document.documentElement,
  modeBtns: () => document.querySelectorAll(".mode-btn"),
  themeBtn: document.getElementById("theme-btn"),
  guideBtn: document.getElementById("guide-btn"),
  guideModal: document.getElementById("guide-modal"),
  guideClose: document.getElementById("guide-close"),
  discoveryWorkspace: document.getElementById("discovery-workspace"),
  ntWorkspace: document.getElementById("nt-workspace"),
  analyzeControls: document.getElementById("analyze-controls"),
  compareControls: document.getElementById("compare-controls"),
  seqInput: document.getElementById("seq-input"),
  inputModeHint: document.getElementById("input-mode-hint"),
  seqName: document.getElementById("seq-name"),
  seqStart: document.getElementById("seq-start"),
  domainSelect: document.getElementById("domain-select"),
  fnSearch: document.getElementById("fn-search"),
  fnCount: document.getElementById("fn-count"),
  pills: document.getElementById("sequence-pills"),
  seqA: document.getElementById("seq-a-select"),
  seqB: document.getElementById("seq-b-select"),
  swapBtn: document.getElementById("swap-btn"),
  lengthSlider: document.getElementById("length-slider"),
  lengthValue: document.getElementById("length-value"),
  ratioSlider: document.getElementById("ratio-slider"),
  ratioValue: document.getElementById("ratio-value"),
  includeRefuted: document.getElementById("include-refuted"),
  runBtn: document.getElementById("run-btn"),
  exportBtn: document.getElementById("export-btn"),
  copyReportBtn: document.getElementById("copy-report-btn"),
  statusMsg: document.getElementById("status-msg"),
  statTarget: document.getElementById("stat-target"),
  statVerified: document.getElementById("stat-verified"),
  statRefuted: document.getElementById("stat-refuted"),
  statSplit: document.getElementById("stat-split"),
  chartContainer: document.getElementById("chart-container"),
  chartTooltip: document.getElementById("chart-tooltip"),
  scaleBtns: () => document.querySelectorAll(".seg-btn"),
  toggleTableBtn: document.getElementById("toggle-table-btn"),
  termPreview: document.getElementById("term-preview"),
  termTableWrap: document.getElementById("term-table-wrap"),
  categoryFilters: document.getElementById("category-filters"),
  conjList: document.getElementById("conjecture-list"),
  legendALabel: document.getElementById("legend-a-label"),
  legendB: document.getElementById("legend-b"),
  legendBLabel: document.getElementById("legend-b-label"),
  legendPred: document.getElementById("legend-pred"),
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
  toast: document.getElementById("toast"),
};

/* Helpers */
function exactText(val) {
  return val === null || val === undefined ? "" : String(val);
}

function toBigInt(val) {
  if (typeof val === "bigint") return val;
  if (typeof val === "string") {
    const clean = val.trim();
    if (/^[+-]?\d+$/.test(clean)) return BigInt(clean);
  }
  return BigInt(Math.trunc(Number(val)));
}

function signedLog10(bigVal) {
  if (bigVal === 0n) return 0;
  const neg = bigVal < 0n;
  const s = (neg ? -bigVal : bigVal).toString();
  const lead = Number(s.slice(0, Math.min(s.length, 6)));
  const exp = s.length - Math.min(s.length, 6);
  const mag = Math.log10(lead) + exp + 1;
  return neg ? -mag : mag;
}

function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function showToast(msg, isError = false) {
  clearTimeout(state.toastTimer);
  els.toast.textContent = msg;
  els.toast.classList.toggle("error", isError);
  els.toast.classList.remove("hidden");
  state.toastTimer = setTimeout(() => els.toast.classList.add("hidden"), 2400);
}

function setStatus(message, isError = false) {
  els.statusMsg.textContent = message;
  els.statusMsg.classList.toggle("error", isError);
}

function applyTheme(theme) {
  els.root.dataset.theme = theme;
  els.themeBtn.textContent = theme === "dark" ? "☀" : "☾";
  try {
    localStorage.setItem("conjecturelab-theme", theme);
  } catch {
    // ignore storage errors
  }
}

function clearResults(message = "Scanning...") {
  state.lastReport = null;
  state.activeFilter = "all";
  els.statTarget.textContent = "—";
  els.statVerified.textContent = "0";
  els.statRefuted.textContent = "0";
  els.statSplit.textContent = "—";
  els.legendALabel.textContent = "Series A";
  els.legendB.classList.add("hidden");
  els.legendPred.classList.add("hidden");
  els.legendCe.classList.add("hidden");
  els.categoryFilters.classList.add("hidden");
  els.categoryFilters.innerHTML = "";
  els.termPreview.textContent = "";
  els.termTableWrap.innerHTML = "";
  els.chartTooltip.classList.add("hidden");
  els.chartContainer.innerHTML = `<div class="empty-state">${escapeHtml(message)}</div><div id="chart-tooltip" class="chart-tooltip hidden" role="tooltip"></div>`;
  els.chartTooltip = document.getElementById("chart-tooltip");
  if (message.includes("Scanning") || message.includes("Comparing")) {
    els.conjList.innerHTML = `<div class="skeleton-card"></div><div class="skeleton-card"></div><div class="skeleton-card"></div>`;
  } else {
    els.conjList.innerHTML = `<div class="empty-state">${escapeHtml(message)}</div>`;
  }
}

function updateInputHint() {
  const raw = els.seqInput.value.trim();
  const low = raw.toLowerCase();
  const match = state.sequences.find((s) => s.id === low);
  if (match) {
    els.inputModeHint.textContent = `Built-in: ${match.description}`;
  } else if (/^[+-]?\d+([\s,]+[+-]?\d+)*$/.test(raw)) {
    const count = raw.split(/[\s,]+/).filter(Boolean).length;
    els.inputModeHint.textContent = `Custom sequence detected (${count} integer${count === 1 ? "" : "s"}).`;
  } else if (!raw) {
    els.inputModeHint.textContent = "Enter a built-in function name or comma-separated integers.";
  } else {
    els.inputModeHint.textContent = "Tip: pick a built-in pill below or enter integers separated by commas/spaces.";
  }
  updateActivePill();
}

/* Data loading */
async function loadSequences() {
  try {
    const res = await fetch("/api/sequences");
    const data = await res.json();
    state.sequences = data.sequences || [];
    state.domains = data.domains || [{ id: "all", label: "All integers" }];
    renderSelectors();
    updateInputHint();
  } catch (err) {
    setStatus(`Failed to load built-in functions: ${err.message}`, true);
    showToast("Failed to reach local ConjectureLab server", true);
  }
}

function renderSequencePills() {
  const query = els.fnSearch.value.trim().toLowerCase();
  els.pills.innerHTML = "";
  const filtered = state.sequences.filter(
    (s) => !query || s.id.toLowerCase().includes(query) || s.description.toLowerCase().includes(query)
  );
  els.fnCount.textContent = String(filtered.length);
  if (!filtered.length) {
    els.pills.innerHTML = `<span class="muted">No matching functions.</span>`;
    return;
  }
  const current = els.seqInput.value.trim().toLowerCase();
  for (const seq of filtered) {
    const pill = document.createElement("button");
    pill.type = "button";
    pill.className = "seq-pill" + (seq.id === current ? " active" : "");
    pill.textContent = seq.id;
    pill.title = `${seq.description}\nPreview: ${seq.preview.map(exactText).join(", ")}`;
    pill.addEventListener("click", () => {
      els.seqInput.value = seq.id;
      els.seqName.value = "";
      els.seqStart.value = "";
      updateInputHint();
      runDiscovery();
    });
    els.pills.appendChild(pill);
  }
}

function renderSelectors() {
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
  renderSequencePills();
}

function updateActivePill() {
  const current = els.seqInput.value.trim().toLowerCase();
  document.querySelectorAll(".seq-pill").forEach((pill) => {
    pill.classList.toggle("active", pill.textContent === current);
  });
}

function setMode(mode, autoRun = true) {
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
  if (autoRun) runDiscovery();
}

function applyPreset(key) {
  const p = EXAMPLE_PRESETS[key];
  if (!p) return;
  document.querySelectorAll(".example-chip").forEach((el) => {
    el.classList.toggle("active", el.dataset.preset === key);
  });
  els.lengthSlider.value = String(p.length || 30);
  els.lengthValue.textContent = els.lengthSlider.value;

  if (p.mode === "compare") {
    els.seqA.value = p.seqA;
    els.seqB.value = p.seqB;
    setMode("compare", true);
    return;
  }
  els.seqInput.value = p.input;
  els.seqName.value = p.name || "";
  els.seqStart.value = p.start || "";
  els.domainSelect.value = p.domain || "all";
  updateInputHint();
  setMode("analyze", true);
}

/* Discovery */
async function runDiscovery() {
  const length = Number(els.lengthSlider.value);
  const trainRatio = Number(els.ratioSlider.value) / 100;
  const includeRefuted = els.includeRefuted.checked;

  if (state.abortCtrl) state.abortCtrl.abort();
  state.abortCtrl = new AbortController();
  const { signal } = state.abortCtrl;

  const loadingMsg =
    state.mode === "compare"
      ? `Comparing ${els.seqA.value || "Function A"} vs ${els.seqB.value || "Function B"}...`
      : `Scanning ${els.seqName.value.trim() || els.seqInput.value.trim().slice(0, 24) || "sequence"}...`;

  clearResults(loadingMsg);
  setStatus(loadingMsg);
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
    setStatus(`Done — ${data.conjectures.length} experimental conjecture(s) evaluated.`);
  } catch (err) {
    if (err.name === "AbortError") return;
    clearResults(err.message);
    setStatus(err.message, true);
  } finally {
    if (state.abortCtrl && state.abortCtrl.signal === signal) {
      els.runBtn.disabled = false;
    }
  }
}

function renderReport(report) {
  const verified = report.conjectures.filter((c) => c.status === "VERIFIED");
  const refuted = report.conjectures.filter((c) => c.status === "REFUTED");
  const holdout = report.total_terms - report.train_terms;

  els.statTarget.textContent = report.target;
  els.statTarget.title = report.target;
  els.statVerified.textContent = String(verified.length);
  els.statRefuted.textContent = String(refuted.length);
  els.statSplit.textContent = `${report.train_terms} / ${holdout}`;

  renderChart(report);
  renderTermPreviewAndTable(report);
  renderCategoryFilters(report.conjectures);
  renderConjectures(report.conjectures);
}

function getBestPredictionSeries(report) {
  if (report.seq_a && report.seq_b) return [];
  const best = report.conjectures.find(
    (c) => c.status === "VERIFIED" && c.predicted_next && c.predicted_next.length > 0 && c.predicted_next.every((s) => /^[+-]?\d+$/.test(s))
  );
  return best ? best.predicted_next : [];
}

function formatBigTick(bigVal) {
  const neg = bigVal < 0n;
  const s = (neg ? -bigVal : bigVal).toString();
  if (s.length > 6) {
    return `${neg ? "-" : ""}${s[0]}.${s[1] || "0"}e+${s.length - 1}`;
  }
  if ((neg ? -bigVal : bigVal) >= 1000n) {
    return `${neg ? "-" : ""}${(Number(neg ? -bigVal : bigVal) / 1000).toFixed(1)}k`;
  }
  return bigVal.toString();
}

function renderChart(report) {
  const indices = report.indices || [];
  const isCompare = Boolean(report.seq_a && report.seq_b);
  const nameA = isCompare ? report.seq_a.name : report.target;
  const nameB = isCompare ? report.seq_b.name : null;
  const seriesA = isCompare ? report.seq_a.values : (report.values || []);
  const seriesB = isCompare ? report.seq_b.values : null;
  const predStrings = getBestPredictionSeries(report);

  els.legendALabel.textContent = nameA;
  els.legendB.classList.toggle("hidden", !isCompare);
  if (isCompare) els.legendBLabel.textContent = nameB;
  els.legendPred.classList.toggle("hidden", predStrings.length === 0);

  const counterSet = new Set(
    report.conjectures
      .filter((c) => c.status === "REFUTED" && c.counterexample_n !== null)
      .map((c) => c.counterexample_n)
  );
  els.legendCe.classList.toggle("hidden", counterSet.size === 0);

  if (!seriesA.length) {
    els.chartContainer.innerHTML = `<div class="empty-state">No sequence values to plot.</div><div id="chart-tooltip" class="chart-tooltip hidden" role="tooltip"></div>`;
    els.chartTooltip = document.getElementById("chart-tooltip");
    return;
  }

  const width = 780;
  const height = 240;
  const pad = { top: 22, right: 24, bottom: 30, left: 68 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const bigA = seriesA.map(toBigInt);
  const bigB = seriesB ? seriesB.map(toBigInt) : null;
  const bigPred = predStrings.map(toBigInt);
  const totalSlots = seriesA.length + bigPred.length;

  const xPos = (i) =>
    totalSlots === 1 ? pad.left + plotW / 2 : pad.left + (i / (totalSlots - 1)) * plotW;

  const allBig = bigA.concat(bigB || [], bigPred);
  const useLog = state.chartScale === "log";

  let minYBig = allBig[0];
  let maxYBig = allBig[0];
  for (const v of allBig) {
    if (v < minYBig) minYBig = v;
    if (v > maxYBig) maxYBig = v;
  }
  if (minYBig === maxYBig) {
    minYBig -= 1n;
    maxYBig += 1n;
  }

  let yPos;
  let midLabel;
  let maxLabel;
  let minLabel;
  if (useLog) {
    const mapped = allBig.map(signedLog10);
    let minL = Math.min(...mapped);
    let maxL = Math.max(...mapped);
    if (minL === maxL) {
      minL -= 1;
      maxL += 1;
    }
    const spanL = maxL - minL;
    yPos = (bigV) => pad.top + plotH - ((signedLog10(bigV) - minL) / spanL) * plotH;
    maxLabel = formatBigTick(maxYBig);
    minLabel = formatBigTick(minYBig);
    midLabel = "log";
  } else {
    const span = maxYBig - minYBig;
    const SCALE = 10000n;
    yPos = (bigV) => {
      const frac = Number(((bigV - minYBig) * SCALE) / span) / Number(SCALE);
      return pad.top + plotH - frac * plotH;
    };
    maxLabel = formatBigTick(maxYBig);
    minLabel = formatBigTick(minYBig);
    midLabel = formatBigTick((maxYBig + minYBig) / 2n);
  }

  const splitIdx = Math.min(report.train_terms, seriesA.length);
  const splitX =
    splitIdx <= 0
      ? pad.left
      : splitIdx >= seriesA.length
        ? xPos(seriesA.length - 1)
        : (xPos(splitIdx - 1) + xPos(splitIdx)) / 2;

  const holdoutEndX = xPos(seriesA.length - 1);
  const pathFor = (bigVals, offset = 0) =>
    bigVals.map((v, i) => `${i === 0 ? "M" : "L"}${xPos(offset + i).toFixed(1)},${yPos(v).toFixed(1)}`).join(" ");

  const areaPath =
    `${pathFor(bigA)} L${xPos(bigA.length - 1).toFixed(1)},${(pad.top + plotH).toFixed(1)} ` +
    `L${xPos(0).toFixed(1)},${(pad.top + plotH).toFixed(1)} Z`;

  const predLine = bigPred.length
    ? `<path d="M${xPos(bigA.length - 1).toFixed(1)},${yPos(bigA[bigA.length - 1]).toFixed(1)} ` +
      bigPred.map((v, i) => `L${xPos(bigA.length + i).toFixed(1)},${yPos(v).toFixed(1)}`).join(" ") +
      `" fill="none" stroke="var(--pred)" stroke-width="2" stroke-dasharray="5 4" />`
    : "";

  const predDots = bigPred
    .map(
      (v, i) =>
        `<circle cx="${xPos(bigA.length + i).toFixed(1)}" cy="${yPos(v).toFixed(1)}" r="3.6" fill="var(--pred)" stroke="var(--bg-elev)" stroke-width="1.5" />`
    )
    .join("");

  const dotsA = bigA
    .map(
      (v, i) =>
        `<circle cx="${xPos(i).toFixed(1)}" cy="${yPos(v).toFixed(1)}" r="3" fill="var(--accent)" stroke="var(--bg-elev)" stroke-width="1" />`
    )
    .join("");

  const lineB = bigB
    ? `<path d="${pathFor(bigB)}" fill="none" stroke="var(--secondary)" stroke-width="2.2" />` +
      bigB
        .map(
          (v, i) =>
            `<circle cx="${xPos(i).toFixed(1)}" cy="${yPos(v).toFixed(1)}" r="2.8" fill="var(--secondary)" stroke="var(--bg-elev)" stroke-width="1" />`
        )
        .join("")
    : "";

  let ceCircles = "";
  for (let i = 0; i < seriesA.length; i++) {
    const nVal = indices[i] ?? i;
    if (counterSet.has(nVal)) {
      ceCircles += `<circle cx="${xPos(i).toFixed(1)}" cy="${yPos(bigA[i]).toFixed(1)}" r="6" fill="var(--bad)" stroke="var(--bg-elev)" stroke-width="2" />`;
    }
  }

  const lastIdxLabel = bigPred.length
    ? `n=${(indices[indices.length - 1] ?? seriesA.length - 1) + bigPred.length} (pred)`
    : `n=${indices[indices.length - 1] ?? seriesA.length - 1}`;

  const gradId = "areaGradA";
  els.chartContainer.innerHTML = `
    <svg id="profile-svg" viewBox="0 0 ${width} ${height}">
      <defs>
        <linearGradient id="${gradId}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="var(--accent)" stop-opacity="0.28" />
          <stop offset="100%" stop-color="var(--accent)" stop-opacity="0.01" />
        </linearGradient>
      </defs>
      <rect x="${splitX.toFixed(1)}" y="${pad.top}" width="${Math.max(0, holdoutEndX - splitX).toFixed(1)}" height="${plotH}" fill="var(--warn)" fill-opacity="0.08" />
      <line x1="${pad.left}" y1="${pad.top}" x2="${pad.left + plotW}" y2="${pad.top}" stroke="var(--grid-line)" />
      <line x1="${pad.left}" y1="${pad.top + plotH / 2}" x2="${pad.left + plotW}" y2="${pad.top + plotH / 2}" stroke="var(--grid-line)" stroke-dasharray="3 4" />
      <line x1="${pad.left}" y1="${pad.top + plotH}" x2="${pad.left + plotW}" y2="${pad.top + plotH}" stroke="var(--border-strong)" />
      <line x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${pad.top + plotH}" stroke="var(--border-strong)" />
      <line x1="${splitX.toFixed(1)}" y1="${pad.top}" x2="${splitX.toFixed(1)}" y2="${pad.top + plotH}" stroke="var(--warn)" stroke-dasharray="4 4" stroke-opacity="0.7" />
      <text x="${Math.max(pad.left + 4, splitX - 6).toFixed(1)}" y="${pad.top - 6}" fill="var(--muted)" font-size="9.5" text-anchor="end" font-family="sans-serif" letter-spacing="0.06em">TRAIN</text>
      <text x="${Math.min(pad.left + plotW - 4, splitX + 6).toFixed(1)}" y="${pad.top - 6}" fill="var(--warn)" font-size="9.5" text-anchor="start" font-family="sans-serif" letter-spacing="0.06em">HOLDOUT</text>
      <text x="${pad.left - 8}" y="${pad.top + 6}" fill="var(--muted)" font-size="10.5" text-anchor="end" font-family="monospace">${escapeHtml(maxLabel)}</text>
      <text x="${pad.left - 8}" y="${pad.top + plotH / 2 + 4}" fill="var(--muted)" font-size="10" text-anchor="end" font-family="monospace">${escapeHtml(midLabel)}</text>
      <text x="${pad.left - 8}" y="${pad.top + plotH + 2}" fill="var(--muted)" font-size="10.5" text-anchor="end" font-family="monospace">${escapeHtml(minLabel)}</text>
      <text x="${pad.left}" y="${height - 8}" fill="var(--muted)" font-size="10.5" font-family="monospace">n=${indices[0] ?? 0}</text>
      <text x="${pad.left + plotW}" y="${height - 8}" fill="var(--muted)" font-size="10.5" text-anchor="end" font-family="monospace">${escapeHtml(lastIdxLabel)}</text>
      <path d="${areaPath}" fill="url(#${gradId})" />
      <path d="${pathFor(bigA)}" fill="none" stroke="var(--accent)" stroke-width="2.4" stroke-linejoin="round" />
      ${lineB}
      ${predLine}
      ${dotsA}
      ${predDots}
      ${ceCircles}
      <line id="hover-line" x1="0" y1="${pad.top}" x2="0" y2="${pad.top + plotH}" stroke="var(--text)" stroke-opacity="0.25" stroke-dasharray="3 3" visibility="hidden" />
      <rect id="hover-capture" x="${pad.left}" y="${pad.top}" width="${plotW}" height="${plotH}" fill="transparent" style="cursor:crosshair" />
    </svg>
    <div id="chart-tooltip" class="chart-tooltip hidden" role="tooltip"></div>
  `;

  els.chartTooltip = document.getElementById("chart-tooltip");
  const svg = document.getElementById("profile-svg");
  const hoverLine = document.getElementById("hover-line");
  const capture = document.getElementById("hover-capture");

  const showAtIndex = (clientX, clientY) => {
    const rect = svg.getBoundingClientRect();
    const relX = ((clientX - rect.left) / rect.width) * width;
    const ratio = (relX - pad.left) / plotW;
    const idx = Math.max(0, Math.min(totalSlots - 1, Math.round(ratio * (totalSlots - 1))));
    const hx = xPos(idx);
    hoverLine.setAttribute("x1", hx.toFixed(1));
    hoverLine.setAttribute("x2", hx.toFixed(1));
    hoverLine.setAttribute("visibility", "visible");

    let html = "";
    if (idx < seriesA.length) {
      const nVal = indices[idx] ?? idx;
      const isHoldout = idx >= report.train_terms;
      const isCe = counterSet.has(nVal);
      const tag = isCe
        ? `<span class="tt-tag ce">counterexample</span>`
        : isHoldout
          ? `<span class="tt-tag">holdout</span>`
          : "";
      html = `<div class="tt-head">n = ${nVal}${tag}</div>`;
      html += `<div class="tt-row">${escapeHtml(nameA)}(${nVal}) = ${escapeHtml(exactText(seriesA[idx]))}</div>`;
      if (isCompare) {
        html += `<div class="tt-row">${escapeHtml(nameB)}(${nVal}) = ${escapeHtml(exactText(seriesB[idx]))}</div>`;
      }
    } else {
      const pIdx = idx - seriesA.length;
      const nVal = (indices[indices.length - 1] ?? seriesA.length - 1) + 1 + pIdx;
      html = `<div class="tt-head">n = ${nVal}<span class="tt-tag">predicted</span></div>`;
      html += `<div class="tt-row">${escapeHtml(nameA)}(${nVal}) ≈ ${escapeHtml(predStrings[pIdx])}</div>`;
    }

    els.chartTooltip.innerHTML = html;
    els.chartTooltip.classList.remove("hidden");

    const box = els.chartContainer.getBoundingClientRect();
    const ttW = els.chartTooltip.offsetWidth || 180;
    let left = clientX - box.left + 14;
    if (left + ttW > box.width - 8) left = Math.max(8, clientX - box.left - ttW - 14);
    const top = Math.max(8, Math.min(box.height - 64, clientY - box.top - 16));
    els.chartTooltip.style.left = `${left}px`;
    els.chartTooltip.style.top = `${top}px`;
  };

  capture.addEventListener("mousemove", (ev) => showAtIndex(ev.clientX, ev.clientY));
  capture.addEventListener("mouseleave", () => {
    hoverLine.setAttribute("visibility", "hidden");
    els.chartTooltip.classList.add("hidden");
  });
}

function renderTermPreviewAndTable(report) {
  const indices = report.indices || [];
  const isCompare = Boolean(report.seq_a && report.seq_b);
  if (isCompare) {
    els.termPreview.textContent =
      `${report.seq_a.name}: [${report.seq_a.values.slice(0, 12).map(exactText).join(", ")}${report.seq_a.values.length > 12 ? ", ..." : ""}]  |  ` +
      `${report.seq_b.name}: [${report.seq_b.values.slice(0, 12).map(exactText).join(", ")}${report.seq_b.values.length > 12 ? ", ..." : ""}]`;
    const rows = report.seq_a.values
      .map((valA, i) => {
        const split = i < report.train_terms ? "train" : "holdout";
        return `<tr><td>${indices[i] ?? i}</td><td>${escapeHtml(exactText(valA))}</td><td>${escapeHtml(exactText(report.seq_b.values[i]))}</td><td><span class="split-pill ${split}">${split}</span></td></tr>`;
      })
      .join("");
    els.termTableWrap.innerHTML = `<table class="term-table"><thead><tr><th>n</th><th>${escapeHtml(report.seq_a.name)}(n)</th><th>${escapeHtml(report.seq_b.name)}(n)</th><th>Split</th></tr></thead><tbody>${rows}</tbody></table>`;
  } else {
    const vals = report.values || report.preview || [];
    els.termPreview.textContent = `${report.target}: [${vals.slice(0, 18).map(exactText).join(", ")}${vals.length > 18 ? ", ..." : ""}]`;
    const rows = vals
      .map((val, i) => {
        const split = i < report.train_terms ? "train" : "holdout";
        return `<tr><td>${indices[i] ?? i}</td><td>${escapeHtml(exactText(val))}</td><td><span class="split-pill ${split}">${split}</span></td></tr>`;
      })
      .join("");
    els.termTableWrap.innerHTML = `<table class="term-table"><thead><tr><th>n</th><th>${escapeHtml(report.target)}(n)</th><th>Split</th></tr></thead><tbody>${rows}</tbody></table>`;
  }
}

function renderCategoryFilters(conjectures) {
  if (!conjectures.length) {
    els.categoryFilters.classList.add("hidden");
    els.categoryFilters.innerHTML = "";
    return;
  }
  const cats = [...new Set(conjectures.map((c) => c.category))];
  const chips = [
    { id: "all", label: `All (${conjectures.length})` },
    { id: "status:VERIFIED", label: `Verified (${conjectures.filter((c) => c.status === "VERIFIED").length})` },
    { id: "status:REFUTED", label: `Refuted (${conjectures.filter((c) => c.status === "REFUTED").length})` },
    ...cats.map((cat) => ({ id: `cat:${cat}`, label: cat.replaceAll("_", " ") })),
  ].filter((ch) => !(ch.id === "status:REFUTED" && conjectures.every((c) => c.status === "VERIFIED")));

  els.categoryFilters.innerHTML = "";
  for (const ch of chips) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "filter-chip" + (state.activeFilter === ch.id ? " active" : "");
    btn.textContent = ch.label;
    btn.addEventListener("click", () => {
      state.activeFilter = ch.id;
      renderCategoryFilters(conjectures);
      renderConjectures(conjectures);
    });
    els.categoryFilters.appendChild(btn);
  }
  els.categoryFilters.classList.remove("hidden");
}

function renderConjectures(conjectures) {
  let list = conjectures;
  if (state.activeFilter.startsWith("status:")) {
    const st = state.activeFilter.slice(7);
    list = conjectures.filter((c) => c.status === st);
  } else if (state.activeFilter.startsWith("cat:")) {
    const cat = state.activeFilter.slice(4);
    list = conjectures.filter((c) => c.category === cat);
  }

  if (!list.length) {
    els.conjList.innerHTML = `<div class="empty-state">No conjectures match the current filter. Try more terms, a different domain, or another preset above.</div>`;
    return;
  }

  els.conjList.innerHTML = "";
  list.forEach((c, idx) => {
    const isRefuted = c.status !== "VERIFIED";
    const catCls = CATEGORY_CLASS[c.category] || "";
    const evidence = isRefuted
      ? `Counterexample at n=${c.counterexample_n} (value=${exactText(c.counterexample_value)})`
      : `Holdout: ${c.holdout_passed}/${c.holdout_total} · Train: ${c.train_passed}`;
    const predHtml =
      !isRefuted && c.predicted_next && c.predicted_next.length
        ? `<div class="pred-row"><span>Next terms:</span>${c.predicted_next.map((v) => `<span class="pred-chip">${escapeHtml(v)}</span>`).join("")}</div>`
        : "";

    const item = document.createElement("article");
    item.className = `conjecture-item${isRefuted ? " refuted" : ""}`;
    item.style.animationDelay = `${Math.min(idx * 35, 240)}ms`;
    item.innerHTML = `
      <div class="conj-top">
        <div class="badges">
          <span class="badge ${isRefuted ? "refuted" : "confirmed"}">${escapeHtml(c.status)}</span>
          <span class="badge category ${catCls}">${escapeHtml(c.category.replaceAll("_", " "))}</span>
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
      ${predHtml}
      <div class="conj-meta">
        <span>${escapeHtml(c.detail || "")}</span>
        <span>${escapeHtml(evidence)}</span>
      </div>
    `;

    item.querySelector(".copy-btn").addEventListener("click", async (ev) => {
      const btn = ev.currentTarget;
      try {
        await navigator.clipboard.writeText(c.statement);
        btn.textContent = "✓ Copied";
        showToast("Formula copied to clipboard");
        setTimeout(() => (btn.textContent = "Copy"), 1400);
      } catch {
        btn.textContent = "Failed";
        showToast("Clipboard permission denied", true);
      }
    });

    els.conjList.appendChild(item);
  });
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
  els.ntPropOut.innerHTML = `<div class="skeleton-card" style="height:80px"></div>`;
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
    els.ntPropOut.innerHTML = `<div class="muted mono">f(1..16) = [${data.preview.map(exactText).join(", ")}]</div>${rows}${findings}`;
  } catch (err) {
    els.ntPropOut.innerHTML = `<div class="nt-error">${escapeHtml(err.message)}</div>`;
  }
}

async function runNtConvolution() {
  els.ntConvOut.innerHTML = `<div class="skeleton-card" style="height:70px"></div>`;
  try {
    const data = await postJson("/api/number-theory/convolution", {
      f: els.ntConvF.value,
      g: els.ntConvG.value,
      max_n: Number(els.ntConvMaxN.value || 24),
    });
    const matches = data.matches.length
      ? data.matches.map((m) => `<div class="nt-match">Identity match (n ≤ ${data.max_n}): ${escapeHtml(m)}</div>`).join("")
      : `<div class="muted">No exact match among built-in functions for n ≤ ${data.max_n}.</div>`;
    els.ntConvOut.innerHTML = `
      <div class="muted mono">${escapeHtml(data.formula)}</div>
      <div class="nt-row"><code class="mono">[${data.values.map(exactText).join(", ")}]</code></div>
      ${matches}
    `;
  } catch (err) {
    els.ntConvOut.innerHTML = `<div class="nt-error">${escapeHtml(err.message)}</div>`;
  }
}

async function runNtModular() {
  els.ntModOut.innerHTML = `<div class="skeleton-card" style="height:80px"></div>`;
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
      <div class="legendre-stats">
        <span>QR count: <strong style="color:var(--good)">${data.quadratic_residues.length}</strong></span>
        <span>Non-residue count: <strong style="color:var(--bad)">${data.non_residues.length}</strong></span>
        <span>QRs mod ${data.p}: <code class="mono">[${data.quadratic_residues.slice(0, 14).join(", ")}${data.quadratic_residues.length > 14 ? ", ..." : ""}]</code></span>
      </div>
      <div class="legendre-grid">${chips}</div>
      ${theorems}
      <div class="muted">${pseudo}</div>
    `;
  } catch (err) {
    els.ntModOut.innerHTML = `<div class="nt-error">${escapeHtml(err.message)}</div>`;
  }
}

async function runNtCrt() {
  els.ntCrtOut.innerHTML = `<div class="skeleton-card" style="height:70px"></div>`;
  try {
    const data = await postJson("/api/number-theory/crt", {
      congruences: els.ntCrtInput.value,
    });
    if (!data.solvable) {
      els.ntCrtOut.innerHTML = `<div class="nt-error">${escapeHtml(data.error)}</div>`;
      return;
    }
    const steps = data.steps
      .map((s, idx) => `<div class="crt-step"><span class="step-num">${idx + 1}</span><span>${escapeHtml(s)}</span></div>`)
      .join("");
    els.ntCrtOut.innerHTML = `<div class="nt-match">${escapeHtml(data.formatted)}</div>${steps}`;
  } catch (err) {
    els.ntCrtOut.innerHTML = `<div class="nt-error">${escapeHtml(err.message)}</div>`;
  }
}

/* Export & Copy */
function exportJson() {
  if (!state.lastReport) {
    showToast("Run discovery before exporting JSON", true);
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
  showToast(`Exported conjecture_${slug}.json`);
}

async function copyReportSummary() {
  if (!state.lastReport) {
    showToast("No report to copy yet", true);
    return;
  }
  const r = state.lastReport;
  const lines = [
    `ConjectureLab — ${r.target} (terms: ${r.total_terms}, train=${r.train_terms}, holdout=${r.total_terms - r.train_terms})`,
    "Note: Experimental conjectures only — not formal proofs.",
    ...r.conjectures.map((c) => `[${c.status}] (${c.score.toFixed(1)} | ${c.category}) ${c.statement}`),
  ];
  try {
    await navigator.clipboard.writeText(lines.join("\n"));
    showToast("Copied full summary to clipboard");
  } catch {
    showToast("Clipboard permission denied", true);
  }
}

/* Event Bindings */
els.modeBtns().forEach((btn) => btn.addEventListener("click", () => setMode(btn.dataset.mode, true)));
els.themeBtn.addEventListener("click", () => {
  applyTheme(els.root.dataset.theme === "dark" ? "light" : "dark");
});
els.guideBtn.addEventListener("click", () => els.guideModal.classList.remove("hidden"));
els.guideClose.addEventListener("click", () => els.guideModal.classList.add("hidden"));
els.guideModal.addEventListener("click", (ev) => {
  if (ev.target === els.guideModal) els.guideModal.classList.add("hidden");
});
document.addEventListener("keydown", (ev) => {
  if (ev.key === "Escape") els.guideModal.classList.add("hidden");
});

document.querySelectorAll(".example-chip").forEach((btn) => {
  btn.addEventListener("click", () => applyPreset(btn.dataset.preset));
});

els.seqInput.addEventListener("input", updateInputHint);
els.seqInput.addEventListener("keydown", (ev) => {
  if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter") {
    ev.preventDefault();
    runDiscovery();
  }
});
[els.seqName, els.seqStart].forEach((el) =>
  el.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") {
      ev.preventDefault();
      runDiscovery();
    }
  })
);
els.fnSearch.addEventListener("input", renderSequencePills);
els.domainSelect.addEventListener("change", runDiscovery);
els.seqA.addEventListener("change", runDiscovery);
els.seqB.addEventListener("change", runDiscovery);
els.swapBtn.addEventListener("click", () => {
  const tmp = els.seqA.value;
  els.seqA.value = els.seqB.value;
  els.seqB.value = tmp;
  runDiscovery();
});

els.lengthSlider.addEventListener("input", () => {
  els.lengthValue.textContent = els.lengthSlider.value;
});
els.lengthSlider.addEventListener("change", runDiscovery);
els.ratioSlider.addEventListener("input", () => {
  els.ratioValue.textContent = `${els.ratioSlider.value}% train`;
});
els.ratioSlider.addEventListener("change", runDiscovery);
els.includeRefuted.addEventListener("change", runDiscovery);
els.runBtn.addEventListener("click", runDiscovery);
els.exportBtn.addEventListener("click", exportJson);
els.copyReportBtn.addEventListener("click", copyReportSummary);

els.scaleBtns().forEach((btn) => {
  btn.addEventListener("click", () => {
    state.chartScale = btn.dataset.scale;
    els.scaleBtns().forEach((b) => b.classList.toggle("active", b === btn));
    if (state.lastReport) renderChart(state.lastReport);
  });
});

els.toggleTableBtn.addEventListener("click", () => {
  state.showTable = !state.showTable;
  els.toggleTableBtn.classList.toggle("active", state.showTable);
  els.termTableWrap.classList.toggle("hidden", !state.showTable);
});

/* NT Lab bindings */
document.querySelectorAll("[data-nt-prop]").forEach((btn) => {
  btn.addEventListener("click", () => {
    els.ntPropSelect.value = btn.dataset.ntProp;
    runNtProperties();
  });
});
document.querySelectorAll("[data-nt-conv]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const [f, g] = btn.dataset.ntConv.split(",");
    els.ntConvF.value = f;
    els.ntConvG.value = g;
    runNtConvolution();
  });
});
document.querySelectorAll("[data-nt-mod]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const [p, a] = btn.dataset.ntMod.split(",");
    els.ntModP.value = p;
    els.ntModA.value = a;
    runNtModular();
  });
});
document.querySelectorAll("[data-nt-crt]").forEach((btn) => {
  btn.addEventListener("click", () => {
    els.ntCrtInput.value = CRT_PRESETS[btn.dataset.ntCrt];
    runNtCrt();
  });
});

els.ntPropBtn.addEventListener("click", runNtProperties);
els.ntConvBtn.addEventListener("click", runNtConvolution);
els.ntModBtn.addEventListener("click", runNtModular);
els.ntCrtBtn.addEventListener("click", runNtCrt);
[els.ntPropMaxN].forEach((el) => el.addEventListener("keydown", (e) => e.key === "Enter" && runNtProperties()));
[els.ntConvMaxN].forEach((el) => el.addEventListener("keydown", (e) => e.key === "Enter" && runNtConvolution()));
[els.ntModP, els.ntModA].forEach((el) => el.addEventListener("keydown", (e) => e.key === "Enter" && runNtModular()));
els.ntCrtInput.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    e.preventDefault();
    runNtCrt();
  }
});

/* Boot */
try {
  const savedTheme = localStorage.getItem("conjecturelab-theme");
  if (savedTheme === "light" || savedTheme === "dark") applyTheme(savedTheme);
} catch {
  // ignore storage errors
}
loadSequences().then(runDiscovery);
