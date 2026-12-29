
const STORAGE_KEY = "ztf-workbench-appearance";
const defaults = { theme: "auto", dayStart: "06:00", nightStart: "18:00" };
const params = new URLSearchParams(window.location.search);
const desktopMode = params.get("desktop") === "1";
let desktopDr24Payload = null;
let desktopRawExport = null;
let desktopRawExportPersisted = false;
const desktopDr24Sessions = new Map();
let desktopActiveWorkspaceId = null;
let desktopDr24Session = null;
let systemCoreRefreshTimer = null;

function activateDesktopDr24Session(workspaceId) {
  const id = workspaceId || null;
  desktopActiveWorkspaceId = id;
  if (!id) {
    desktopDr24Session = null;
    desktopDr24Payload = null;
    desktopRawExport = null;
    desktopRawExportPersisted = false;
    return null;
  }
  if (!desktopDr24Sessions.has(id)) {
    desktopDr24Sessions.set(id, {
      objectIds: "",
      payload: null,
      rawExport: null,
      rawExportPersisted: false,
      resultsHtml: "",
      provenanceText: "",
      statusText: "No DR24 objects loaded.",
      payloadObjectIds: "",
      lastAttemptFailure: null,
      featureResults: {},
      featurePolicies: {},
      savedFeatureReports: [],
      featureReportsLoaded: false,
      progress: null
    });
  }
  desktopDr24Session = desktopDr24Sessions.get(id);
  desktopDr24Payload = desktopDr24Session.payload;
  desktopRawExport = desktopDr24Session.rawExport;
  desktopRawExportPersisted = desktopDr24Session.rawExportPersisted;
  return desktopDr24Session;
}

async function syncDesktopDr24Session() {
  const active = await fetchJson("/v1/workspaces/active");
  return activateDesktopDr24Session(active.workspace?.workspace_id || null);
}
function desktopTranslate(value) { return value; }
function translateDesktopText() {}

const state = {
  oid: params.get("oid") || "",
  survey: params.get("survey") || "ztf",
  observations: [],
  result: null,
};
let storedSettings = { theme: "system", workspace_directory: null, max_import_bytes: 250 * 1024 * 1024, day_start: "06:00", night_start: "18:00" };
function localPreferences() {
  try { return { ...defaults, ...JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}") }; }
  catch { return { ...defaults }; }
}
function timeToMinutes(value) {
  const parts = value.split(":").map(Number);
  return parts[0] * 60 + parts[1];
}
function resolveTheme(p) {
  if (["deep-space", "alpha", "light"].includes(p.theme)) return p.theme;
  if (p.theme === "system") return window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "system";
  const minutes = new Date().getHours() * 60 + new Date().getMinutes();
  const day = timeToMinutes(p.dayStart), night = timeToMinutes(p.nightStart);
  const isDay = day < night ? minutes >= day && minutes < night : minutes >= day || minutes < night;
  return isDay ? "light" : "alpha";
}
function applyTheme(p) { document.documentElement.dataset.theme = resolveTheme(p); }
function readPreferencesFromServer(payload) {
  storedSettings = { ...storedSettings, ...payload };
  return { theme: payload.theme || defaults.theme, dayStart: payload.day_start || defaults.dayStart, nightStart: payload.night_start || defaults.nightStart };
}
async function persistPreferences(p) {
  const body = { ...storedSettings, theme: p.theme, day_start: p.dayStart, night_start: p.nightStart };
  try {
    const saved = await fetchJson("/v1/settings", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    storedSettings = saved;
    localStorage.setItem(STORAGE_KEY, JSON.stringify(p));
    setConnectionState("Settings saved", true);
  } catch {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(p));
    setConnectionState("Settings local only", false);
  }
  applyTheme(p);
}
async function initializePreferences() {
  let preferences;
  try {
    preferences = readPreferencesFromServer(await fetchJson("/v1/settings"));
    if (desktopMode) setConnectionState("API ready", true);
  } catch {
    preferences = localPreferences();
    if (desktopMode) setConnectionState("Local settings unavailable", false);
  }
  applyTheme(preferences);
  const themeButton = document.getElementById("themeButton");
  const popover = document.getElementById("themePopover");
  const themeSelect = document.getElementById("themeSelect");
  const dayStart = document.getElementById("dayStart");
  const nightStart = document.getElementById("nightStart");
  themeSelect.value = preferences.theme;
  dayStart.value = preferences.dayStart;
  nightStart.value = preferences.nightStart;
  themeButton.addEventListener("click", () => { popover.hidden = !popover.hidden; });
  themeSelect.addEventListener("change", () => { preferences.theme = themeSelect.value; void persistPreferences(preferences); });
  dayStart.addEventListener("change", () => { preferences.dayStart = dayStart.value; void persistPreferences(preferences); });
  nightStart.addEventListener("change", () => { preferences.nightStart = nightStart.value; void persistPreferences(preferences); });
  window.matchMedia("(prefers-color-scheme: light)").addEventListener("change", () => {
    if (preferences.theme === "system") applyTheme(preferences);
  });
  setInterval(() => { if (preferences.theme === "auto") applyTheme(preferences); }, 60000);
}
void initializePreferences();

function setConnectionState(label, ok) {
  const node = document.querySelector(".connection-state");
  if (!node) return;
  node.innerHTML = '<span class="status-dot"></span>' + desktopTranslate(label);
  node.querySelector(".status-dot").style.background =
    ok === false ? "var(--color-warning)" : "var(--color-success)";
}
function setObjectIdentity() {
  const label = state.oid || "Select an object";
  document.getElementById("viewTitle").textContent = label;
  document.querySelector(".object-identity strong").textContent = label;
}
function escapeHtml(value) {
  return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#039;");
}
let desktopTokenPromise = null;
function getDesktopApiToken() {
  if (params.get("desktop") !== "1") return Promise.resolve(null);
  if (!desktopTokenPromise) {
    const pending = new Promise((resolve, reject) => {
      let timeout = null;
      const readToken = () => {
        const getter = window.pywebview?.api?.get_api_token;
        if (typeof getter !== "function") return false;
        if (timeout !== null) window.clearTimeout(timeout);
        Promise.resolve().then(() => getter()).then(resolve, reject);
        return true;
      };
      if (readToken()) return;
      timeout = window.setTimeout(
        () => reject(new Error("Desktop authentication bridge did not become ready.")),
        10000
      );
      window.addEventListener("pywebviewready", () => {
        if (!readToken()) {
          reject(new Error("Desktop authentication bridge is unavailable."));
        }
      }, { once: true });
    });
    desktopTokenPromise = pending.catch(error => {
      desktopTokenPromise = null;
      throw error;
    });
  }
  return desktopTokenPromise;
}

if (params.get("desktop") === "1") {
  document.addEventListener("click", event => {
    const anchor = event.target instanceof Element
      ? event.target.closest("a[href]")
      : null;
    if (!anchor) return;
    const target = new URL(anchor.getAttribute("href"), window.location.href);
    if (target.origin !== window.location.origin) {
      event.preventDefault();
      event.stopImmediatePropagation();
    }
  }, true);
  window.open = () => null;
}

async function fetchJsonWithProgress(url, options, onProgress) {
  const headers = { Accept: "application/json", ...((options && options.headers) || {}) };
  const token = await getDesktopApiToken();
  if (token) headers.Authorization = "Bearer " + token;
  const response = await fetch(url, { ...(options || {}), headers });
  const requestId = response.headers.get("X-Request-ID");
  if (!response.ok) {
    const body = await response.text();
    let payload = {};
    try { payload = body ? JSON.parse(body) : {}; } catch { /* Keep the HTTP status. */ }
    const error = new Error(payload.message || ("HTTP " + response.status));
    error.status = response.status;
    error.code = payload.code || "http_error";
    error.requestId = payload.request_id || requestId;
    throw error;
  }
  const totalHeader = response.headers.get("Content-Length");
  const contentEncoding = response.headers.get("Content-Encoding");
  const byteCountsMatch = !contentEncoding || contentEncoding.toLowerCase() === "identity";
  const total = byteCountsMatch && totalHeader && /^\d+$/.test(totalHeader)
    ? Number(totalHeader)
    : null;
  if (!response.body || typeof response.body.getReader !== "function") {
    const payload = await response.json();
    if (onProgress) onProgress(null, "Response received; validating");
    return payload;
  }
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let received = 0, bodyText = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    received += value.byteLength;
    bodyText += decoder.decode(value, { stream: true });
    if (onProgress) {
      const percent = total && total > 0 ? Math.min(99, Math.floor(received / total * 100)) : null;
      onProgress(percent, total ? "Downloading response" : "Receiving response · size unknown");
    }
  }
  bodyText += decoder.decode();
  let payload;
  try { payload = bodyText ? JSON.parse(bodyText) : {}; }
  catch {
    const error = new Error("The DR24 response was not valid JSON.");
    error.code = "invalid_response_json";
    error.requestId = requestId;
    throw error;
  }
  if (onProgress) onProgress(null, "Response received; validating");
  return payload;
}

async function fetchJson(url, options) {
  const headers = {
    Accept: "application/json",
    ...((options && options.headers) || {}),
  };
  const token = await getDesktopApiToken();
  if (token) headers.Authorization = "Bearer " + token;
  const response = await fetch(url, {
    ...(options || {}),
    headers,
  });
  if (!response.ok) {
    let payload = {};
    try { payload = await response.json(); } catch { /* Keep the HTTP status when no JSON error body exists. */ }
    const error = new Error(payload.message || ("HTTP " + response.status));
    error.status = response.status;
    error.code = payload.code || "http_error";
    error.requestId = payload.request_id || response.headers.get("X-Request-ID");
    throw error;
  }
  return response.json();
}
function clearPrediction() {
  document.getElementById("predictedClass").textContent = "—";
  document.getElementById("topProbability").textContent = "—";
  document.getElementById("conformalSet").textContent = "—";
  document.getElementById("conformalAlpha").textContent = "conformal coverage";
  document.getElementById("oodPercentile").textContent = "—";
  document.getElementById("probabilityList").innerHTML =
    '<div class="muted">No durable scientific result loaded.</div>';
  document.getElementById("featureSchema").textContent = "—";
  document.getElementById("modelValue").textContent = "—";
  document.getElementById("calibrationValue").textContent = "—";
  document.getElementById("oodValue").textContent = "—";
  document.getElementById("provenanceValue").textContent = "—";
  document.getElementById("calibrationState").textContent = "—";
  document.getElementById("conformalState").textContent = "—";
  document.getElementById("oodState").textContent = "—";
  document.getElementById("datasetProvenance").textContent = "—";
  document.getElementById("modelProvenance").textContent = "—";
  document.getElementById("schemaProvenance").textContent = "—";
}

function renderPrediction(prediction) {
  if (!prediction) {
    clearPrediction();
    return;
  }
  const probabilities = Object.entries(prediction.probabilities || {}).sort((a, b) => b[1] - a[1]);
  const top = probabilities[0];
  document.getElementById("predictedClass").textContent = prediction.predicted_class || "—";
  document.getElementById("topProbability").textContent = top ? (top[1] * 100).toFixed(1) + "%" : "—";
  const rows = document.getElementById("probabilityList");
  rows.innerHTML = "";
  probabilities.slice(0, 8).forEach(([label, probability]) => {
    const row = document.createElement("div");
    row.className = "prob-row";
    row.innerHTML = "<span>" + escapeHtml(label) + "</span><div class=\"bar\"><i style=\"width:" +
      Math.max(0, Math.min(100, probability * 100)).toFixed(2) + "%\"></i></div><b>" +
      (probability * 100).toFixed(1) + "%</b>";
    rows.appendChild(row);
  });
  const conformal = prediction.conformal || [];
  document.getElementById("conformalSet").textContent =
    conformal.length ? conformal[0].prediction_set_size + " classes" : "—";
  document.getElementById("conformalAlpha").textContent =
    conformal.length && conformal[0].alpha != null
      ? "α = " + Number(conformal[0].alpha).toFixed(2)
      : "conformal coverage";
  const ood = prediction.ood;
  document.getElementById("oodPercentile").textContent =
    ood && ood.anomaly_percentile != null ? Number(ood.anomaly_percentile).toFixed(1) : "—";
}
function renderResult(record, durable = true) {
  state.result = record;
  const payload = record.payload || {};
  renderPrediction(payload.prediction);
  document.getElementById("viewSubtitle").textContent =
    (durable ? "Durable scientific result · " : "Live analysis result · ") + record.schema_version + " · " + record.model_version;
  document.getElementById("featureSchema").textContent = payload.feature_schema_version || "—";
  document.getElementById("objectIdValue").textContent = record.oid || state.oid || "—";
  document.getElementById("modelChip").textContent = record.model_version || "—";
  document.getElementById("modelValue").textContent =
    record.model_version + " · " + (payload.model_family || "—");
  document.getElementById("calibrationValue").textContent =
    (payload.diagnostics || {}).calibration || "—";
  document.getElementById("oodValue").textContent = (payload.diagnostics || {}).ood || "—";
  document.getElementById("provenanceValue").textContent =
    payload.observation_provenance ? "source-backed" : "stored result";
  document.getElementById("calibrationState").textContent =
    (payload.diagnostics || {}).calibration || "—";
  document.getElementById("conformalState").textContent =
    (payload.diagnostics || {}).conformal || "—";
  document.getElementById("oodState").textContent =
    (payload.diagnostics || {}).ood || "—";
  document.getElementById("datasetProvenance").textContent =
    payload.observation_provenance?.source || "—";
  document.getElementById("modelProvenance").textContent =
    payload.model_provenance?.model_version || record.model_version || "—";
  document.getElementById("schemaProvenance").textContent =
    payload.feature_schema_version || record.schema_version || "—";
  document.getElementById("resultState").textContent = "complete";
  renderLightCurve(document.getElementById("lightCurveSvg"), payload.observations || state.observations);
}
function renderLightCurve(svg, observations) {
  if (!svg) return;
  svg.querySelectorAll(".dynamic-light-curve, .chart-message").forEach(node => node.remove());
  const usable = observations.map(item => ({ mjd: Number(item.mjd), mag: Number(item.mag) }))
    .filter(item => Number.isFinite(item.mjd) && Number.isFinite(item.mag));
  if (!usable.length) {
    svg.insertAdjacentHTML("beforeend",
      '<text x="450" y="140" text-anchor="middle" class="chart-message">No photometric points available</text>');
    return;
  }
  const xs = usable.map(item => item.mjd), ys = usable.map(item => item.mag);
  const xmin = Math.min(...xs), xmax = Math.max(...xs), ymin = Math.min(...ys), ymax = Math.max(...ys);
  const xspan = Math.max(xmax - xmin, 1e-9), yspan = Math.max(ymax - ymin, 1e-9);
  const plot = usable.sort((a, b) => a.mjd - b.mjd).map(item => ({
    x: ((item.mjd - xmin) / xspan) * 900,
    y: 240 - ((item.mag - ymin) / yspan) * 200,
  }));
  const group = document.createElementNS("http://www.w3.org/2000/svg", "g");
  group.setAttribute("class", "dynamic-light-curve");
  const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("class", "curve-line");
  path.setAttribute("d", plot.map((p, i) => (i ? "L" : "M") + p.x.toFixed(2) + " " + p.y.toFixed(2)).join(" "));
  group.appendChild(path);
  const points = document.createElementNS("http://www.w3.org/2000/svg", "g");
  points.setAttribute("class", "points");
  plot.forEach(point => {
    const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    circle.setAttribute("cx", point.x.toFixed(2)); circle.setAttribute("cy", point.y.toFixed(2)); circle.setAttribute("r", "3");
    points.appendChild(circle);
  });
  group.appendChild(points); svg.appendChild(group);
}
async function loadObject() {
  setObjectIdentity();
  if (!state.oid) {
    setConnectionState("Object required", false);
    document.getElementById("viewSubtitle").textContent = "Provide ?oid=<object-id> to load scientific data";
    document.getElementById("resultState").textContent = "idle";
    return;
  }
  setConnectionState("Loading…");
  try {
    const result = await fetchJson("/v1/objects/" + encodeURIComponent(state.oid) +
      "/results/latest?survey=" + encodeURIComponent(state.survey));
    renderResult(result); setConnectionState("API ready"); return;
  } catch (error) {
    if (error.status !== 404) setConnectionState("API unavailable", false);
  }
  try {
    const payload = await fetchJson("/v1/objects/" + encodeURIComponent(state.oid) +
      "/observations?survey=" + encodeURIComponent(state.survey));
    state.observations = payload.observations || [];
    renderLightCurve(document.getElementById("lightCurveSvg"), state.observations);
    document.getElementById("viewSubtitle").textContent = "Live normalized observations · no durable result yet";
    document.getElementById("resultState").textContent = "observations only";
    setConnectionState("API ready");
  } catch {
    setConnectionState("API unavailable", false);
    document.getElementById("viewSubtitle").textContent = "Unable to load observations or durable results";
  }
}
async function runAnalysis() {
  const button = document.getElementById("runAnalysisButton");
  const oid = typeof state.oid === "string" ? state.oid.trim() : "";
  if (!oid) {
    setConnectionState("Enter an object ID before analysis", false);
    return;
  }
  button.disabled = true; button.textContent = "Running…";
  try {
    const result = await fetchJson("/v1/objects/" + encodeURIComponent(oid) + "/analysis", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ survey: state.survey }),
    });
    renderResult({ schema_version: result.schema_version || "1.0", model_version: result.model_version, payload: result }, false);
    setConnectionState("Analysis complete");
  } catch { setConnectionState("Analysis failed", false); }
  finally { button.disabled = false; button.textContent = "Run analysis"; }
}
const mainCanvas = document.querySelector(".main-canvas");
const overviewMarkup = mainCanvas.innerHTML;

const titles = {
  overview: ["Object analysis", "Scientific overview"],
  observations: ["Observations", "Normalized observation stream"],
  dr24: ["DR24 Explorer", "Native DR24 light curve · raw data only"],
  features: ["Features", "Scientific Feature Engine output"],
  classification: ["Classification", "Model prediction and probabilities"],
  uncertainty: ["Uncertainty, OOD and anomaly", "Separate diagnostic outputs"],
  provenance: ["Provenance", "Traceable scientific metadata"],
  batch: ["Batch jobs", "Durable analysis jobs"],
  catalog: ["Catalog", "Catalog query and export module"],
  reports: ["Reports", "Scientific report generation module"],
  validation: ["Scientific Validation", "Release-blocking scientific evidence and provenance"],
  "desktop-home": ["Scientific Overview", "Live application state, saved analyses and scientific evidence"],
  workspaces: ["Workspaces", "Create and open workspaces"],
  sources: ["Data source", "Active source and retrieval contract"],
  "desktop-provenance": ["Provenance", "Retrieval metadata and evidence"],
  "desktop-export": ["Reports and exports", "Raw JSON export and reproducibility metadata"],
  "desktop-settings": ["Settings", "Local application settings"],
  "desktop-help": ["Help", "User guide and scientific scope"],
};

function renderSystemCore(payload) {
  const root = document.getElementById("systemCoreMetrics");
  if (!root) return;
  if (!payload) {
    root.innerHTML = '<p class="muted">System telemetry unavailable.</p>';
    return;
  }
  const percentTile = (label, item, key) => {
    const valid = item && item.status === "available" &&
      Number.isFinite(item.load_percent);
    const value = valid ? Math.max(0, Math.min(100, item.load_percent)) : null;
    const level = value === null ? "unknown" :
      value < 34 ? "low" : value < 68 ? "medium" : "high";
    const shown = value === null ? "N/A" : value.toFixed(1) + "%";
    const active = key === "gpu" && item?.active === true;
    const dot = key === "gpu"
      ? '<i class="system-core-dot ' + (item?.active === null ? "unknown" : active ? "active" : "off") + '" aria-hidden="true"></i>'
      : "";
    const note = value === null
      ? escapeHtml(item?.status || "unavailable")
      : (key === "gpu" && item.measurement === "maximum_engine_utilization"
        ? "maximum engine" : "current load");
    return '<div class="system-core-item" data-metric="' + key + '">' +
      '<div class="system-core-heading"><span>' + dot + escapeHtml(label) +
      '</span><strong class="system-core-value ' + level + '">' + shown + '</strong></div>' +
      '<div class="system-core-track" aria-hidden="true"><span class="system-core-fill ' +
      level + '" style="width:' + (value === null ? "0" : value) + '%"></span></div>' +
      '<small>' + note + '</small></div>';
  };
  const npu = payload.npu || {};
  const npuMode = ["Active", "Standby", "Off"].includes(npu.mode) ? npu.mode : "Unknown";
  const npuClass = npuMode === "Active" ? "active" :
    npuMode === "Standby" ? "standby" :
      npuMode === "Off" ? "off" : "unknown";
  const npuDot = npuMode === "Active" ? "active" :
    npuMode === "Unknown" ? "unknown" : "off";
  root.innerHTML = [
    percentTile("CPU Load", payload.cpu, "cpu"),
    percentTile("GPU Load", payload.gpu, "gpu"),
    '<div class="system-core-item" data-metric="npu">' +
      '<div class="system-core-heading"><span><i class="system-core-dot ' + npuDot +
      '" aria-hidden="true"></i>NPU Mode</span><strong class="system-core-mode ' +
      npuClass + '">' + escapeHtml(npuMode) + '</strong></div>' +
      '<div class="system-core-track system-core-mode-track"><span class="system-core-fill ' +
      npuClass + '" style="width:' + (npuMode === "Active" ? "100" : "0") +
      '%"></span></div><small>' + escapeHtml(npu.status || "status unavailable") + '</small></div>',
    percentTile("RAM Load", payload.ram, "ram")
  ].join("");
}
function startSystemCorePolling() {
  if (systemCoreRefreshTimer !== null) window.clearTimeout(systemCoreRefreshTimer);
  const refresh = async () => {
    try {
      renderSystemCore(await fetchJson("/v1/system-core"));
    } catch {
      renderSystemCore(null);
    }
    if (document.getElementById("systemCoreMetrics")) {
      systemCoreRefreshTimer = window.setTimeout(refresh, 5000);
    } else {
      systemCoreRefreshTimer = null;
    }
  };
  void refresh();
}

async function renderDesktopHome() {
  mainCanvas.innerHTML = [
    '<section class="mission-banner">',
      '<div class="mission-banner-copy">',
        '<div class="eyebrow">ZTF CLASSIFIER · SCIENTIFIC MISSION CONTROL</div>',
        '<h1 id="viewTitle">Scientific Overview</h1>',
        '<p id="viewSubtitle">Explore ZTF data, review saved analyses and monitor scientific evidence.</p>',
      '</div>',
      '<div class="mission-gate" id="missionGateBadge" data-state="warning">',
        '<span class="mission-gate-indicator"></span><span>SCIENTIFIC GATE: CHECKING</span>',
      '</div>',
    '</section>',
    '<section class="mission-metrics" aria-label="Platform summary">',
      '<article class="mission-metric metric-source"><span class="metric-icon" aria-hidden="true">◉</span><div><small>PRIMARY DATA SOURCE</small><strong>IRSA ZTF DR24</strong><span>Native light-curve records</span></div></article>',
      '<article class="mission-metric"><span class="metric-icon" aria-hidden="true">▣</span><div><small>ACTIVE WORKSPACES</small><strong id="missionWorkspaceCount">—</strong><span id="missionWorkspaceDetail">Checking local workspaces</span></div></article>',
      '<article class="mission-metric"><span class="metric-icon" aria-hidden="true">◈</span><div><small>SAVED ANALYSIS RESULTS</small><strong id="missionResultCount">—</strong><span>Durable result records</span></div></article>',
      '<article class="mission-metric metric-gate"><span class="metric-icon" aria-hidden="true">⚠</span><div><small>SCIENTIFIC VALIDATION</small><strong id="missionValidationStatus">CHECKING</strong><span id="missionValidationDetail">Fail-closed release gate</span></div></article>',
    '</section>',
    '<section class="mission-main-grid">',
      '<article class="mission-panel mission-lightcurve">',
        '<div class="mission-panel-header"><div><div class="mission-panel-title"><span class="panel-symbol">⌁</span>Light-curve workspace</div><div class="mission-panel-subtitle" id="missionCurveSubtitle">Latest saved scientific result · no demo data</div></div>',
          '<button class="mission-link-button" id="missionOpenCatalog" type="button">Result catalog <span aria-hidden="true">→</span></button>',
        '</div>',
        '<div class="mission-chart-wrap">',
          '<svg id="missionLightCurveSvg" viewBox="0 0 900 280" preserveAspectRatio="none" role="img" aria-label="Light curve from the latest saved scientific result">',
            '<g class="grid-lines"><line x1="0" y1="55" x2="900" y2="55"></line><line x1="0" y1="110" x2="900" y2="110"></line><line x1="0" y1="165" x2="900" y2="165"></line><line x1="0" y1="220" x2="900" y2="220"></line></g>',
          '</svg>',
          '<div class="axis-label x">MJD →</div><div class="axis-label y">mag</div>',
        '</div>',
        '<div class="mission-chart-footer"><span id="missionCurveObject">No saved light curve loaded.</span><span id="missionCurveCount">— observations</span></div>',
      '</article>',
      '<article class="mission-panel mission-status-panel">',
        '<div class="mission-panel-header"><div><div class="mission-panel-title"><span class="panel-symbol">⌁</span>Mission status</div><div class="mission-panel-subtitle">Live application and evidence state</div></div></div>',
        '<div id="missionStatusRows" class="mission-status-rows"><p class="muted">Reading application status…</p></div>',
        '<button class="mission-primary-button" id="missionViewValidation" type="button">View scientific validation <span aria-hidden="true">→</span></button>',
      '</article>',
    '</section>',
    '<section class="mission-bottom-grid">',
      '<article class="mission-panel">',
        '<div class="mission-panel-header"><div><div class="mission-panel-title"><span class="panel-symbol">✧</span>Analysis review</div><div class="mission-panel-subtitle">Persisted results available for review</div></div></div>',
        '<div id="missionReviewQueue" class="mission-list"><p class="muted">Loading saved results…</p></div>',
      '</article>',
      '<article class="mission-panel">',
        '<div class="mission-panel-header"><div><div class="mission-panel-title"><span class="panel-symbol">◷</span>Recent operations</div><div class="mission-panel-subtitle">Recorded asynchronous analysis jobs</div></div><button class="mission-link-button" id="missionOpenJobs" type="button">View all <span aria-hidden="true">→</span></button></div>',
        '<div id="missionRecentOperations" class="mission-list"><p class="muted">Loading analysis jobs…</p></div>',
      '</article>',
      '<article class="mission-panel mission-health-panel system-core-panel">',
        '<div class="mission-panel-header"><div><div class="mission-panel-title"><span class="panel-symbol">◉</span>System Core</div><div class="mission-panel-subtitle">Live hardware telemetry · monitoring only</div></div></div>',
        '<div id="systemCoreMetrics" class="system-core-metrics"><p class="muted">Reading system telemetry…</p></div>',
      '</article>',
    '</section>',
    '<div class="mission-footer-note">Scientific data and status values come from the local API. Missing evidence remains visible and is never shown as PASS.</div>'
  ].join("");
  setViewHeading("desktop-home");

  document.getElementById("missionOpenCatalog").addEventListener("click", () => showView("catalog"));
  document.getElementById("missionOpenJobs").addEventListener("click", () => showView("batch"));
  document.getElementById("missionViewValidation").addEventListener("click", () => showView("validation"));

  const requests = await Promise.allSettled([
    fetchJson("/health"),
    fetchJson("/v1/workspaces"),
    fetchJson("/v1/workspaces/active"),
    fetchJson("/v1/model"),
    fetchJson("/v1/scientific-validation"),
    fetchJson("/v1/jobs?limit=5"),
    fetchJson("/v1/catalog/results?limit=8")
  ]);
  const valueAt = index => requests[index].status === "fulfilled" ? requests[index].value : null;
  const health = valueAt(0);
  const workspaceList = valueAt(1);
  const activeResponse = valueAt(2);
  const model = valueAt(3);
  const gate = valueAt(4);
  const jobsPage = valueAt(5);
  const catalog = valueAt(6);
  startSystemCorePolling();
  const activeWorkspace = activeResponse?.workspace || null;
  const lastOperation = activeWorkspace?.last_operation || null;
  const jobs = Array.isArray(jobsPage?.items) ? jobsPage.items : [];
  const results = Array.isArray(catalog?.items) ? catalog.items : [];

  const activeCount = Array.isArray(workspaceList?.items)
    ? workspaceList.items.filter(item => item.is_active).length
    : null;
  document.getElementById("missionWorkspaceCount").textContent =
    activeCount === null ? "—" : String(activeCount);
  document.getElementById("missionWorkspaceDetail").textContent =
    activeCount === null ? "Workspace service unavailable" :
      (activeWorkspace ? "Active: " + activeWorkspace.name : "No active workspace");
  document.getElementById("missionResultCount").textContent =
    catalog && Number.isInteger(catalog.total) ? String(catalog.total) : "—";

  const gateStatus = gate?.status || "UNAVAILABLE";
  document.getElementById("missionValidationStatus").textContent = gateStatus;
  document.getElementById("missionValidationDetail").textContent = gate
    ? String((gate.blockers || []).length) + " release blocker(s)"
    : "Validation service unavailable";
  const gateBadge = document.getElementById("missionGateBadge");
  gateBadge.dataset.state = gateStatus === "PASS" ? "good" : "warning";
  gateBadge.lastElementChild.textContent = "SCIENTIFIC GATE: " + gateStatus.replaceAll("_", " ");

  const retrievalStatus = !activeWorkspace ? "NO WORKSPACE" :
    !lastOperation ? "NOT RUN" : String(lastOperation.status || "UNKNOWN");
  const retrievalDetail = !activeWorkspace ? "Create or open a workspace" :
    !lastOperation ? "No DR24 request recorded" :
      "Last request: " + String(lastOperation.completed_at_utc || lastOperation.started_at_utc || "time unavailable");
  const modelStatus = model ? "REGISTERED" : "UNAVAILABLE";
  const modelDetail = model
    ? String(model.model_version || "Model version available")
    : "Model registry did not return an artifact";
  const apiHealthy = health?.status === "ok";
  if (apiHealthy) setConnectionState("Local API online", true);
  else setConnectionState("Local API unavailable", false);

  const statusRows = [
    ["Local API", apiHealthy ? "ONLINE" : "UNAVAILABLE", apiHealthy ? "good" : "danger"],
    ["DR24 acquisition", retrievalStatus, retrievalStatus === "SUCCEEDED" ? "good" : (retrievalStatus === "FAILED" || retrievalStatus === "INTERRUPTED" ? "danger" : "neutral")],
    ["Workspace", activeWorkspace ? "ACTIVE" : "NOT OPEN", activeWorkspace ? "good" : "warning"],
    ["Model registry", modelStatus, model ? "good" : "warning"],
    ["Scientific validation", gateStatus, gateStatus === "PASS" ? "good" : "warning"]
  ];
  document.getElementById("missionStatusRows").innerHTML = statusRows.map(row =>
    '<div class="mission-status-row"><span><i class="mission-status-icon ' + row[2] + '"></i>' +
    escapeHtml(row[0]) + '</span><strong class="mission-status-value ' + row[2] + '">' +
    escapeHtml(row[1]) + '</strong></div>'
  ).join("");

  const jobsContainer = document.getElementById("missionRecentOperations");
  if (!jobsPage) {
    jobsContainer.innerHTML = '<p class="muted">Analysis job service is unavailable.</p>';
  } else if (!jobs.length) {
    jobsContainer.innerHTML = '<p class="mission-empty">No analysis jobs have been recorded.</p>';
  } else {
    jobsContainer.innerHTML = jobs.slice(0, 5).map(job =>
      '<div class="mission-operation-row"><span class="mission-operation-dot ' +
      (String(job.status).toLowerCase() === "succeeded" ? "good" :
        (String(job.status).toLowerCase() === "failed" ? "danger" : "neutral")) +
      '"></span><div class="mission-operation-copy"><strong>' + escapeHtml(job.oid) +
      '</strong><span>' + escapeHtml(job.status) + ' · ' + escapeHtml(job.updated_at || job.created_at || "time unavailable") +
      '</span></div></div>'
    ).join("");
  }

  const reviewQueue = document.getElementById("missionReviewQueue");
  if (!catalog) {
    reviewQueue.innerHTML = '<p class="muted">Saved result catalog is unavailable.</p>';
  } else if (!results.length) {
    reviewQueue.innerHTML = '<p class="mission-empty">No saved scientific results are available yet. Results will appear here after a completed analysis.</p>';
  } else {
    reviewQueue.innerHTML = results.slice(0, 5).map(item => {
      const predicted = item.payload?.prediction?.predicted_class || "No prediction field";
      return '<button class="mission-review-item" type="button" data-mission-result="' +
        escapeHtml(item.result_id) + '"><span class="mission-review-oid">' +
        escapeHtml(item.oid) + '</span><span class="mission-review-class">' +
        escapeHtml(predicted) + '</span><span class="mission-review-date">' +
        escapeHtml(item.created_at || "time unavailable") + '</span><span aria-hidden="true">→</span></button>';
    }).join("");
    reviewQueue.querySelectorAll("[data-mission-result]").forEach(button => {
      button.addEventListener("click", async () => {
        button.disabled = true;
        try {
          const record = await fetchJson("/v1/results/" + encodeURIComponent(button.dataset.missionResult));
          state.result = record;
          state.oid = record.oid;
          await showView("overview", { result: record });
        } catch {
          setConnectionState("Saved result could not be opened", false);
          button.disabled = false;
        }
      });
    });
  }

  const chartResult = results.find(item =>
    Array.isArray(item.payload?.observations) && item.payload.observations.length > 0
  );
  const chartSvg = document.getElementById("missionLightCurveSvg");
  if (chartResult) {
    renderLightCurve(chartSvg, chartResult.payload.observations);
    document.getElementById("missionCurveObject").textContent =
      "Object " + chartResult.oid + " · saved result";
    document.getElementById("missionCurveCount").textContent =
      String(chartResult.payload.observations.length) + " observations";
    document.getElementById("missionCurveSubtitle").textContent =
      "Latest available saved result · normalized observation data";
  } else {
    renderLightCurve(chartSvg, []);
    document.getElementById("missionCurveObject").textContent =
      "No saved result contains light-curve observations.";
    document.getElementById("missionCurveCount").textContent = "No data";
  }

  if (!workspaceList && !activeResponse && !model && !gate && !jobsPage && !catalog && !health) {
    setConnectionState("Local services unavailable", false);
  }
}

function renderDesktopSources() {
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">DATA SOURCE</div><h1 id="viewTitle"></h1><p id="viewSubtitle"></p></div></div>
    <section class="panel">
      <div class="panel-title">IRSA ZTF DR24 Lightcurves HATS</div>
      <div class="panel-subtitle">Active preview source</div>
      <dl class="metadata">
        <div><dt>Release</dt><dd>DR24</dd></div>
        <div><dt>Search index</dt><dd>objectid</dd></div>
        <div><dt>Filters</dt><dd>g / r / i</dd></div>
        <div><dt>Request limit</dt><dd>1–10 OIDs</dd></div>
        <div><dt>Network requirement</dt><dd>Internet connection required</dd></div>
        <div><dt>Fallback source</dt><dd>Not used</dd></div>
      </dl>
    </section>
    <section class="panel">
      <div class="panel-title">Data contract</div>
      <ul>
        <li>Raw time is preserved in the HMJD column; HMJD is not the same as MJD.</li>
        <li>Native ZTF magnitude and magnitude error are preserved.</li>
        <li>catflags are preserved; no masking or row removal is applied.</li>
        <li>Each OID remains a separate record; no physical-source grouping is performed.</li>
      </ul>
    </section>`;
  setViewHeading("sources");
}

async function renderDesktopWorkspaces() {
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">WORKSPACES</div><h1 id="viewTitle"></h1><p id="viewSubtitle"></p></div></div>
    <section class="panel">
      <div class="panel-title">Create workspace</div>
      <p class="muted">Each workspace stores its operation history and exports in the app's user-data directory.</p>
      <form id="workspaceCreateForm" class="workspace-create-form">
        <label for="workspaceName">Workspace name</label>
        <input id="workspaceName" name="name" type="text" maxlength="64" required placeholder="e.g. Transient-object review">
        <button class="primary-button" type="submit">Create workspace</button>
      </form>
      <p id="workspaceStatus" class="muted" role="status">Loading workspaces…</p>
    </section>
    <section class="panel">
      <div class="panel-title">Saved workspaces</div>
      <div id="workspaceList" class="workspace-list"></div>
    </section>`;
  setViewHeading("workspaces");

  const status = document.getElementById("workspaceStatus");
  const list = document.getElementById("workspaceList");
  const form = document.getElementById("workspaceCreateForm");
  const nameInput = document.getElementById("workspaceName");
  const navigationItems = Array.from(document.querySelectorAll(".nav-item"));
  const setNavigationLocked = locked => {
    navigationItems.forEach(item => { item.disabled = locked; });
  };

  async function refreshWorkspaces() {
    const payload = await fetchJson("/v1/workspaces");
    const items = Array.isArray(payload.items) ? payload.items : [];
    if (!items.length) {
      list.innerHTML = '<p class="muted">No workspaces created yet.</p>';
    } else {
      list.innerHTML = items.map(item => {
        const active = item.is_active;
        const label = active ? "Active" : item.status === "CORRUPT" ? "Needs review" : "Saved";
        const operation = item.last_operation;
        const operationText = operation
          ? operation.status + " · " + (operation.returned_oids || []).length +
            "/" + (operation.requested_oids || []).length + " OID"
          : "No operations recorded yet";
        const exportText = item.last_export
          ? "Last export: " + item.last_export.file_name
          : "No export saved yet";
        return `
          <article class="workspace-list-item">
            <div>
              <strong>${escapeHtml(item.name)}</strong>
              <small>${escapeHtml(label)} · ${escapeHtml(item.created_at_utc || "")}</small>
              <small>Last operation: ${escapeHtml(operationText)}</small>
              <small>${escapeHtml(exportText)}</small>
            </div>
            <div class="workspace-actions">
              <button class="text-button" type="button" data-open-workspace="${escapeHtml(item.workspace_id)}" ${active ? "disabled" : ""}>${active ? "Active workspace" : "Open"}</button>
              ${item.last_export ? '<button class="text-button" type="button" data-restore-export="' + escapeHtml(item.workspace_id) + '" data-export-file="' + escapeHtml(item.last_export.file_name) + '">Restore export</button>' : ""}
            </div>
          </article>`;
      }).join("");
      list.querySelectorAll("[data-open-workspace]").forEach(button => {
        button.addEventListener("click", async () => {
          button.disabled = true;
          setNavigationLocked(true);
          try {
            await fetchJson("/v1/workspaces/" + encodeURIComponent(button.dataset.openWorkspace) + "/open", { method: "POST" });
            await syncDesktopDr24Session();
            status.textContent = "Workspace opened and set as active.";
            await refreshWorkspaces();
          } catch (error) {
            status.textContent = "Could not open workspace: " + (error.message || "Unknown error");
            button.disabled = false;
          } finally {
            setNavigationLocked(false);
          }
        });
      });
      list.querySelectorAll("[data-restore-export]").forEach(button => {
        button.addEventListener("click", async () => {
          button.disabled = true;
          setNavigationLocked(true);
          try {
            const workspaceId = button.dataset.restoreExport;
            const activeWorkspace = await fetchJson("/v1/workspaces/active");
            if (activeWorkspace.workspace?.workspace_id !== workspaceId) {
              await fetchJson("/v1/workspaces/" + encodeURIComponent(workspaceId) + "/open", { method: "POST" });
            }
            await syncDesktopDr24Session();
            const restored = await fetchJson(
              "/v1/workspaces/exports/" + encodeURIComponent(button.dataset.exportFile) +
              "?workspace_id=" + encodeURIComponent(workspaceId)
            );
            desktopRawExport = restored;
            desktopDr24Payload = restored.source_payload || null;
            desktopRawExportPersisted = true;
            if (desktopDr24Session) {
              desktopDr24Session.rawExport = restored;
              desktopDr24Session.payload = restored.source_payload || null;
              desktopDr24Session.rawExportPersisted = true;
              desktopDr24Session.objectIds = (restored.source_payload?.provenance?.requested_oids || []).join(", ");
              desktopDr24Session.payloadObjectIds = desktopDr24Session.objectIds;
              desktopDr24Session.resultsHtml =
                '<section class="panel muted">Raw export restored. The source payload and provenance are available. Load the OIDs to rebuild the light-curve view.</section>';
              desktopDr24Session.provenanceText = JSON.stringify(
                restored.source_payload?.provenance || {}, null, 2
              );
              desktopDr24Session.statusText =
                "Raw export restored. Load the OIDs to rebuild the light-curve view.";
              desktopDr24Session.lastAttemptFailure = null;
            }
            status.textContent = "Latest export restored from workspace.";
            showView("desktop-export");
          } catch (error) {
            status.textContent = "Could not restore export: " + (error.message || "Unknown error");
            button.disabled = false;
          } finally {
            setNavigationLocked(false);
          }
        });
      });
    }
    status.textContent = items.length + " saved workspaces · active workspace: " + (payload.active_workspace_id || "None");
  }

  form.addEventListener("submit", async event => {
    event.preventDefault();
    const name = nameInput.value.trim();
    if (!name) return;
    const submit = form.querySelector("button[type=submit]");
    submit.disabled = true;
    setNavigationLocked(true);
    try {
      await fetchJson("/v1/workspaces", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name })
      });
      await syncDesktopDr24Session();
      nameInput.value = "";
      status.textContent = "Workspace created.";
      await refreshWorkspaces();
    } catch (error) {
      status.textContent = "Could not create workspace: " + (error.message || "Unknown error");
    } finally {
      submit.disabled = false;
      setNavigationLocked(false);
    }
  });

  try {
    await refreshWorkspaces();
  } catch (error) {
    status.textContent = "Could not load workspaces: " + (error.message || "Unknown error");
  }
}

function renderDesktopProvenance() {
  const provenance = desktopDr24Payload?.provenance;
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">PROVENANCE</div><h1 id="viewTitle"></h1><p id="viewSubtitle"></p></div></div>
    <section class="panel">
      <div class="panel-title">Provenance status</div>
      <p class="muted">${provenance ? "Data was retrieved from the DR24 source." : "NOT RUN · No data retrieval has been performed."}</p>
      <pre class="report-content" id="desktopProvenanceJson">${provenance ? escapeHtml(JSON.stringify(provenance, null, 2)) : "NOT RUN"}</pre>
    </section>`;
  setViewHeading("desktop-provenance");
}

async function downloadDesktopRawExport() {
  if (!desktopRawExport) {
    setConnectionState("No DR24 export available", false);
    return;
  }
  const exportPayload = desktopRawExport;
  const ownerWorkspaceId = desktopActiveWorkspaceId;
  const ownerSession = desktopDr24Session;
  const alreadyPersisted = ownerSession?.rawExportPersisted ?? desktopRawExportPersisted;
  const button = document.getElementById("desktopDownloadJson") ||
    document.getElementById("dr24ExportButton");
  if (button) button.disabled = true;
  try {
    let metadata = null;
    if (!alreadyPersisted) {
      if (!ownerWorkspaceId || !ownerSession) {
        throw new Error("Open the workspace that owns this DR24 result before exporting.");
      }
      const status = document.getElementById("dr24Status");
      if (status) status.textContent = "Saving the raw JSON export to its workspace…";
      metadata = await fetchJson(
        "/v1/workspaces/exports?workspace_id=" + encodeURIComponent(ownerWorkspaceId),
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(exportPayload)
        }
      );
      ownerSession.rawExportPersisted = true;
      if (desktopDr24Session === ownerSession) desktopRawExportPersisted = true;
    }
    const blob = new Blob([JSON.stringify(exportPayload, null, 2)], {
      type: "application/json"
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    const ids = exportPayload.source_payload?.provenance?.requested_oids || [];
    link.download = "ztf-dr24-batch-" + ids.join("_") + "-raw-export.json";
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    setConnectionState(metadata
      ? "Export saved to owning workspace · SHA-256 " + metadata.sha256.slice(0, 12)
      : "Restored workspace export downloaded");
    const status = document.getElementById("dr24Status");
    if (status) status.textContent = metadata
      ? "Raw JSON export saved and download started."
      : "Restored workspace export download started.";
  } catch (error) {
    const detail = error.message || "The export could not be saved.";
    setConnectionState("Workspace export failed (" + (error.status || "storage") + ")", false);
    const status = document.getElementById("dr24Status");
    if (status) status.textContent = "Export failed: " + detail +
      (error.requestId ? " · Diagnostic ID: " + error.requestId : "");
  } finally {
    if (button) button.disabled = false;
  }
}

function renderDesktopExport() {
  const available = Boolean(desktopRawExport?.source_payload?.records?.length);
  const provenance = desktopDr24Payload?.provenance || {};
  const availabilityMessage = available
    ? "Ready to download"
    : desktopDr24Payload
      ? "No returned records · export unavailable."
      : "NOT RUN · Retrieve DR24 data first.";
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">EXPORT</div><h1 id="viewTitle"></h1><p id="viewSubtitle"></p></div></div>
    <section class="panel">
      <div class="panel-title">Raw JSON export</div>
      <p class="muted">${availabilityMessage}</p>
      <dl class="metadata">
        <div><dt>Export schema</dt><dd>${available ? "ztf-dr24-raw-export-v0.3" : "—"}</dd></div>
        <div><dt>Requested OIDs</dt><dd>${escapeHtml((provenance.requested_oids || []).join(", ") || "—")}</dd></div>
        <div><dt>Returned OIDs</dt><dd>${escapeHtml((provenance.returned_oids || []).join(", ") || "—")}</dd></div>
        <div><dt>Missing OIDs</dt><dd>${escapeHtml((provenance.missing_oids || []).join(", ") || "—")}</dd></div>
      </dl>
      <button class="primary-button" id="desktopDownloadJson" type="button" ${available ? "" : "disabled"}>Download JSON file</button>
    </section>`;
  setViewHeading("desktop-export");
  const button = document.getElementById("desktopDownloadJson");
  button.addEventListener("click", downloadDesktopRawExport);
}

async function renderDesktopSettings() {
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">SETTINGS</div><h1 id="viewTitle"></h1><p id="viewSubtitle"></p></div></div>
    <section class="panel">
      <div class="panel-title">Display settings</div>
      <p>Use the settings button in the application header to change the theme.</p>
      <p class="muted">Settings and workspace files are stored in the Windows user-data directory. Uninstalling the app does not delete user data.</p>
    </section>
    <section class="panel">
      <div class="panel-title">Connection status</div>
      <p id="desktopSettingsStatus" class="muted">Checking local service…</p>
    </section>`;
  setViewHeading("desktop-settings");
  const status = document.getElementById("desktopSettingsStatus");
  try {
    await fetchJson("/v1/settings");
    status.textContent = "Local service is available.";
  } catch {
    status.textContent = "Local service is unavailable.";
  }
}

function renderDesktopHelp() {
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">HELP & ABOUT</div><h1 id="viewTitle"></h1><p id="viewSubtitle"></p></div></div>
    <section class="panel">
      <div class="panel-title">Quick guide</div>
      <ol>
        <li>Create or open a workspace from the Workspaces page. DR24 retrieval does not start without an active workspace.</li>
        <li>Open the DR24 Explorer.</li>
        <li>Enter one to ten positive ZTF object IDs.</li>
        <li>Run the retrieval and review the request status. A missing workspace is a preflight requirement, not a DR24 source failure.</li>
        <li>Review the native light curve, raw observation table, diagnostic QC and descriptive statistics.</li>
        <li>Review acquisition provenance and download the raw JSON + QC export.</li>
      </ol>
    </section>
    <section class="panel">
      <div class="panel-title">Limitations</div>
      <ul>
        <li>Live retrieval requires an internet connection.</li>
        <li>QC in this preview is diagnostic and is not production-approved.</li>
        <li>Descriptive statistics are not model features.</li>
        <li>Classification and anomaly detection are not run in this preview.</li>
        <li>An OID is a catalog identifier. It does not prove physical-source identity.</li>
      </ul>
    </section>`;
  setViewHeading("desktop-help");
}

function setViewHeading(view) {
  const heading = document.getElementById("viewTitle");
  const subtitle = document.getElementById("viewSubtitle");
  heading.textContent = desktopTranslate(
    view === "overview" ? (state.oid || "Select an object") : titles[view][0]
  );
  subtitle.textContent = desktopTranslate(titles[view][1]);
}

function bindOverviewActions() {
  const runButton = document.getElementById("runAnalysisButton");
  const exportButton = document.getElementById("exportReportButton");
  if (runButton) runButton.addEventListener("click", runAnalysis);
  if (exportButton) exportButton.addEventListener("click", exportCurrentReport);
}

async function exportCurrentReport() {
  if (!state.result || !state.result.result_id) {
    setConnectionState("No durable result to export", false);
    return;
  }
  try {
    const response = await fetch(
      "/v1/results/" + encodeURIComponent(state.result.result_id) + "/report",
      { headers: { Accept: "text/markdown" } },
    );
    if (!response.ok) throw new Error("HTTP " + response.status);
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "ztf-analysis-" + state.result.result_id + ".md";
    link.click();
    URL.revokeObjectURL(url);
    setConnectionState("Report ready");
  } catch {
    setConnectionState("Report export failed", false);
  }
}

function renderCatalogShell() {
  mainCanvas.innerHTML = `
    <div class="canvas-header">
      <div><div class="eyebrow">SCIENTIFIC CATALOG</div><h1 id="viewTitle">Catalog</h1>
      <p id="viewSubtitle">Persisted scientific results</p></div>
      <div class="object-actions"><button class="secondary-button" id="catalogExport">Export CSV</button></div>
    </div>
    <section class="panel"><div class="panel-header"><div>
      <div class="panel-title">Durable results</div><div class="panel-subtitle" id="catalogSummary">Loading…</div>
    </div></div>
    <div class="catalog-table-wrap"><table class="metadata"><thead><tr>
      <th>Object</th><th>Survey</th><th>Model</th><th>Prediction</th><th>Created</th><th>Result</th>
    </tr></thead><tbody id="catalogRows"></tbody></table></div></section>`;
}

async function loadCatalog() {
  renderCatalogShell();
  try {
    const page = await fetchJson("/v1/catalog/results?limit=100");
    document.getElementById("catalogSummary").textContent =
      page.total + " persisted result(s)" + (page.has_next ? " · more available" : "");
    const rows = document.getElementById("catalogRows");
    rows.innerHTML = page.items.map(item => {
      const prediction = item.payload?.prediction?.predicted_class || "—";
      return "<tr><td>" + escapeHtml(item.oid) + "</td><td>" +
        escapeHtml(item.survey) + "</td><td>" + escapeHtml(item.model_version) +
        "</td><td>" + escapeHtml(prediction) + "</td><td>" +
        escapeHtml(item.created_at) + "</td><td><button class=\"text-button\" data-result-id=\"" +
        escapeHtml(item.result_id) + "\">Open</button></td></tr>";
    }).join("") || '<tr><td colspan="6">No durable results.</td></tr>';
    rows.querySelectorAll("[data-result-id]").forEach(button => {
      button.addEventListener("click", async () => {
        const record = await fetchJson("/v1/results/" + encodeURIComponent(button.dataset.resultId));
        state.result = record;
        state.oid = record.oid;
        showView("overview");
      });
    });
    document.getElementById("catalogExport").addEventListener("click", () => {
      window.location.href = "/v1/catalog/results.csv?limit=1000";
    });
    setConnectionState("Catalog ready");
  } catch {
    setConnectionState("Catalog unavailable", false);
  }
}

async function loadBatchJobs() {
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">WORKSPACE</div><h1 id="viewTitle">Batch jobs</h1>
    <p id="viewSubtitle">Durable asynchronous analysis jobs</p></div></div>
    <section class="panel"><div class="panel-header"><div>
      <div class="panel-title">Job queue</div><div class="panel-subtitle" id="jobsSummary">Loading…</div>
    </div></div><div class="catalog-table-wrap"><table class="metadata"><thead><tr>
      <th>Object</th><th>Status</th><th>Model</th><th>Updated</th><th>Result</th>
    </tr></thead><tbody id="jobRows"></tbody></table></div></section>`;
  try {
    const page = await fetchJson("/v1/jobs?limit=100");
    document.getElementById("jobsSummary").textContent = page.items.length + " recent job(s)";
    const rows = document.getElementById("jobRows");
    rows.innerHTML = page.items.map(job =>
      "<tr><td>" + escapeHtml(job.oid) + "</td><td>" + escapeHtml(job.status) +
      "</td><td>" + escapeHtml(job.model_version || "default") + "</td><td>" +
      escapeHtml(job.updated_at) + "</td><td>" +
      (job.scientific_result_id
        ? '<button class="text-button" data-job-result="' + escapeHtml(job.scientific_result_id) + '">Open result</button>'
        : "—") + "</td></tr>"
    ).join("") || '<tr><td colspan="5">No jobs.</td></tr>';
    rows.querySelectorAll("[data-job-result]").forEach(button => {
      button.addEventListener("click", async () => {
        state.result = await fetchJson("/v1/results/" + encodeURIComponent(button.dataset.jobResult));
        state.oid = state.result.oid;
        showView("overview");
      });
    });
    setConnectionState("Jobs ready");
  } catch {
    setConnectionState("Jobs unavailable", false);
  }
}

async function loadReportView() {
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">SCIENTIFIC REPORT</div><h1 id="viewTitle">Report</h1>
    <p id="viewSubtitle">Deterministic report from a durable scientific result</p></div>
    <div class="object-actions"><button class="primary-button" id="reportDownload">Export Markdown</button></div></div>
    <section class="panel"><pre id="reportContent" class="report-content">Loading…</pre></section>`;
  if (!state.result?.result_id) {
    document.getElementById("reportContent").textContent = "Select a durable result from Catalog or Batch jobs first.";
    document.getElementById("reportDownload").disabled = true;
    return;
  }
  try {
    const response = await fetch("/v1/results/" + encodeURIComponent(state.result.result_id) + "/report");
    if (!response.ok) throw new Error("HTTP " + response.status);
    const markdown = await response.text();
    document.getElementById("reportContent").textContent = markdown;
    document.getElementById("reportDownload").addEventListener("click", exportCurrentReport);
    setConnectionState("Report ready");
  } catch {
    document.getElementById("reportContent").textContent = "Report unavailable.";
    setConnectionState("Report unavailable", false);
  }
}

function renderAnalysisModule(view) {
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">SCIENTIFIC ANALYSIS</div><h1 id="viewTitle"></h1>
    <p id="viewSubtitle"></p></div></div>
    <section class="panel"><div id="moduleContent"></div></section>`;
  setViewHeading(view);
  const payload = state.result?.payload || {};
  const target = document.getElementById("moduleContent");
  if (view === "observations") {
    const observations = payload.observations || state.observations;
    target.innerHTML = "<h2>Normalized observations</h2><p>" + observations.length +
      " observation(s) available.</p><pre>" + escapeHtml(JSON.stringify(observations, null, 2)) + "</pre>";
  } else if (view === "features") {
    target.innerHTML = "<h2>Scientific features</h2><p>" +
      Object.keys(payload.features || {}).length + " feature(s).</p><pre>" +
      escapeHtml(JSON.stringify(payload.features || {}, null, 2)) + "</pre>";
  } else if (view === "classification") {
    target.innerHTML = "<h2>Classification</h2><pre>" +
      escapeHtml(JSON.stringify(payload.prediction || {}, null, 2)) + "</pre>";
  } else if (view === "uncertainty") {
    target.innerHTML = "<h2>Uncertainty and OOD diagnostics</h2><pre>" +
      escapeHtml(JSON.stringify({
        conformal: payload.prediction?.conformal || [],
        ood: payload.prediction?.ood || null,
        scientific_anomaly: payload.prediction?.scientific_anomaly || null,
        diagnostics: payload.diagnostics || {},
      }, null, 2)) + "</pre>";
  } else {
    target.innerHTML = "<h2>Provenance</h2><pre>" +
      escapeHtml(JSON.stringify({
        observation: payload.observation_provenance || {},
        feature: payload.feature_provenance || {},
        model: payload.model_provenance || {},
      }, null, 2)) + "</pre>";
  }
}

async function loadValidationDashboard() {
  mainCanvas.innerHTML = `
    <div class="canvas-header"><div><div class="eyebrow">RELEASE GATE</div><h1 id="viewTitle">Scientific Validation</h1>
    <p id="viewSubtitle">Independent evidence status · fail-closed release boundary</p></div></div>
    <section class="metric-grid">
      <article class="metric-card"><span>Product gate</span><strong id="validationStatus">—</strong><small>release-blocking scope</small></article>
      <article class="metric-card"><span>Product benchmarks</span><strong id="validationBenchmarks">—</strong><small>required evidence sets</small></article>
      <article class="metric-card"><span>Blocked checks</span><strong id="validationBlockers">—</strong><small>must reach zero for product gate</small></article>
    </section>
    <section class="panel">
      <div class="panel-header"><div><div class="panel-title">Product validation gate</div><div class="panel-subtitle">These benchmarks are release-blocking. Missing evidence remains BLOCKED.</div></div></div>
      <div class="catalog-table-wrap"><table class="metadata"><thead><tr><th>Benchmark</th><th>Role</th><th>Status</th><th>Blockers</th></tr></thead><tbody id="validationProductRows"></tbody></table></div>
    </section>
    <section class="panel">
      <div class="panel-header"><div><div class="panel-title">Evidence status and interpretation</div><div class="panel-subtitle">Source reachability is provenance evidence, not scientific validation.</div></div></div>
      <div class="object-actions">
        <button class="primary-button" id="validationProbeRunButton" type="button">Run source probe</button>
        <button class="secondary-button" id="validationProbeRefreshButton" type="button">Refresh probe status</button>
      </div>
      <p id="validationProbeExecution" class="muted" role="status">Checking saved probe status…</p>
      <p id="validationEvidenceNote" class="muted" role="status"></p>
      <p class="muted">A PASS requires a valid immutable evidence manifest, a benchmark result report, all required scientific checks, and complete provenance. Downloading source data or passing a CI workflow does not satisfy these requirements by itself.</p>
      <div class="panel-subtitle">Source provenance probe</div>
      <div id="validationProbe" class="panel-title">—</div>
      <pre id="validationProbeDetails" class="report-content"></pre>
    </section>`;
  try {
    const payload = await fetchJson("/v1/scientific-validation");
    const benchmarks = Array.isArray(payload.benchmarks) ? payload.benchmarks : [];
    const product = payload.product_gate || {};
    const productItems = benchmarks.filter(item => item.validation_scope === "product");
    const productBlockers = Array.isArray(product.blockers) ? product.blockers :
      (Array.isArray(payload.blockers) ? payload.blockers : []);
    const renderRows = items => items.map(item =>
      "<tr><td>" + escapeHtml(item.benchmark_id) + "</td><td>" +
      escapeHtml(item.evaluation_role) + "</td><td>" + escapeHtml(item.status) +
      "</td><td>" + escapeHtml((item.blockers || []).join("; ") || "—") + "</td></tr>"
    ).join("") || '<tr><td colspan="4">No benchmarks are registered for this scope.</td></tr>';
    document.getElementById("validationStatus").textContent = product.status || payload.status || "NOT_VERIFIED";
    document.getElementById("validationBenchmarks").textContent = productItems.length;
    document.getElementById("validationBlockers").textContent = productBlockers.length;
    document.getElementById("validationProductRows").innerHTML = renderRows(productItems);
    const missingManifest = productBlockers.some(item => item.includes("immutable evidence manifest is missing"));
    const missingReport = productBlockers.some(item => item.includes("benchmark evidence report is missing"));
    document.getElementById("validationEvidenceNote").textContent =
      missingManifest || missingReport
        ? "NOT VERIFIED — this installation does not contain all required local benchmark evidence. Source acquisition and source probes do not count as completed benchmark evaluation."
        : productBlockers.length
          ? "NOT VERIFIED — one or more required scientific checks or provenance conditions remain unresolved."
          : "Product benchmark evidence is present. Review every benchmark result and required check before treating the gate as verified.";
    const probe = payload.source_probe;
    const probeItems = Array.isArray(probe?.sources) ? probe.sources : [];
    const reachable = probeItems.filter(item => item.status === "REACHABLE").length;
    document.getElementById("validationProbe").textContent =
      probe ? reachable + "/" + probeItems.length + " sources reachable" : "not run";
    document.getElementById("validationProbeDetails").textContent =
      JSON.stringify({
        interpretation: payload.interpretation,
        product_gate: product,
        source_probe: probe
      }, null, 2);

    const probeExecutionNode = document.getElementById("validationProbeExecution");
    const probeRunButton = document.getElementById("validationProbeRunButton");
    const probeRefreshButton = document.getElementById("validationProbeRefreshButton");
    async function refreshProbeExecution() {
      try {
        const execution = await fetchJson("/v1/scientific-validation/source-probe");
        if (!probeExecutionNode.isConnected) return;
        const sourceSummary = execution.source_count !== undefined
          ? " · " + execution.reachable_count + "/" + execution.source_count +
            " reachable (" + (execution.source_status || "NOT_VERIFIED") + ")"
          : "";
        const outputSummary = execution.output_path
          ? " · Evidence: " + execution.output_path : "";
        probeExecutionNode.textContent =
          (execution.status || "NOT_RUN") + sourceSummary + outputSummary;
        const active = ["QUEUED", "RUNNING"].includes(execution.status);
        probeRunButton.disabled = active;
        if (execution.source_probe) {
          const items = Array.isArray(execution.source_probe.sources)
            ? execution.source_probe.sources : [];
          const reachable = items.filter(item => item.status === "REACHABLE").length;
          document.getElementById("validationProbe").textContent =
            reachable + "/" + items.length + " sources reachable";
          document.getElementById("validationProbeDetails").textContent =
            JSON.stringify(execution.source_probe, null, 2);
        }
        if (active) {
          window.setTimeout(() => {
            if (probeExecutionNode.isConnected) void refreshProbeExecution();
          }, 1000);
        }
      } catch (error) {
        if (probeExecutionNode.isConnected) {
          probeExecutionNode.textContent =
            "Status unavailable: " + (error.message || "API unavailable");
          probeRunButton.disabled = false;
        }
      }
    }
    probeRefreshButton.addEventListener("click", refreshProbeExecution);
    probeRunButton.addEventListener("click", async () => {
      probeRunButton.disabled = true;
      probeExecutionNode.textContent = "QUEUED — saving the source-probe job.";
      try {
        await fetchJson(
          "/v1/scientific-validation/source-probe",
          { method: "POST" }
        );
        await refreshProbeExecution();
      } catch (error) {
        probeExecutionNode.textContent =
          "FAILED — " + (error.message || "Source probe could not be queued.");
        setConnectionState("Source probe failed", false);
        probeRunButton.disabled = false;
      }
    });
    await refreshProbeExecution();

    setConnectionState(
      product.status === "PASS" ? "Product scientific gate PASS" : "Product scientific gate NOT VERIFIED",
      product.status === "PASS"
    );
  } catch (error) {
    document.getElementById("validationEvidenceNote").textContent =
      "Scientific validation data could not be loaded: " + (error.message || "API unavailable");
    setConnectionState("Scientific validation unavailable", false);
  }
}


async function loadDR24Explorer() {
  mainCanvas.innerHTML = [
    '<div class="canvas-header"><div><div class="eyebrow">SOURCE EXPLORER · EXPERIMENTAL</div>',
    '<h1 id="viewTitle">DR24 Explorer</h1>',
    '<p id="viewSubtitle">Native DR24 data and experimental source-native features. No model inference.</p></div></div>',
    '<section class="panel"><div class="panel-header"><div><div class="panel-title">Indexed multi-OID lookup</div>',
    '<div class="panel-subtitle">Enter 1–10 positive ZTF DR24 object IDs. Separate OIDs remain separate records; no broad catalog scan is performed.</div></div></div>',
    '<div style="display:flex;gap:12px;align-items:end;flex-wrap:wrap;padding:12px 0">',
    '<label for="dr24ObjectIds">DR24 object IDs</label>',
    '<textarea id="dr24ObjectIds" rows="3" placeholder="One or more OIDs, separated by commas or spaces" style="min-width:min(100%,520px)"></textarea>',
    desktopMode ? '<button class="secondary-button" id="dr24SampleButton" type="button">Tested sample OIDs</button><small class="muted">These two sample OIDs are separate records.</small>' : '',
    '<button class="primary-button" id="dr24LoadButton" type="button">Load raw light curves</button>',
    '<button class="secondary-button dr24-export-button" id="dr24ExportButton" type="button" disabled title="Available after a successful DR24 acquisition">Download raw JSON + QC</button>',
    '</div><p id="dr24Status" class="muted" role="status">No DR24 objects loaded.</p>',
    '<div id="dr24Progress" class="dr24-progress" data-state="active" hidden aria-live="polite"><div class="dr24-progress-heading"><span id="dr24ProgressLabel">Preparing request…</span><strong id="dr24ProgressValue">Waiting…</strong></div><div id="dr24ProgressTrack" class="dr24-progress-track" role="progressbar" aria-label="DR24 data retrieval progress" aria-valuemin="0" aria-valuemax="100" aria-valuetext="Waiting for the source response"><span id="dr24ProgressFill" class="dr24-progress-fill"></span></div><small id="dr24ProgressNote" class="muted">The percentage appears only when the response size is available.</small></div></section>',
    '<div id="dr24Results"><section class="panel muted">Enter up to 10 OIDs to inspect native DR24 records.</section></div>',
    '<section class="panel" id="dr24SavedFeatureReportsPanel"><div class="panel-header"><div><div class="panel-title">Saved DR24 feature reports</div>',
    '<div class="panel-subtitle">Hash-verified JSON reports stored in the active workspace</div></div></div>',
    '<div id="dr24SavedFeatureReportList" class="muted">Loading saved reports…</div></section>',
    '<section class="panel"><div class="panel-header"><div><div class="panel-title">Acquisition provenance</div>',
    '<div class="panel-subtitle">Source, schema, query, missing OIDs and payload hashes</div></div></div>',
    '<pre id="dr24Provenance" class="report-content">No acquisition performed.</pre></section>'
  ].join("");
  setViewHeading("dr24");
  translateDesktopText(mainCanvas);
  const input = document.getElementById("dr24ObjectIds");
  const loadButton = document.getElementById("dr24LoadButton");
  const exportButton = document.getElementById("dr24ExportButton");
  const sampleButton = document.getElementById("dr24SampleButton");
  function setDr24Progress(label, percent = null, state = "active", targetSession = session) {
    if (targetSession) targetSession.progress = { label, percent, state };
    // A request may finish after the user switches workspaces. Keep its state
    // in the owning session, but never paint it over another workspace.
    if (targetSession && targetSession !== desktopDr24Session) return;
    const progress = document.getElementById("dr24Progress");
    if (!progress) return;
    const progressLabel = document.getElementById("dr24ProgressLabel");
    const progressValue = document.getElementById("dr24ProgressValue");
    const progressTrack = document.getElementById("dr24ProgressTrack");
    const progressFill = document.getElementById("dr24ProgressFill");
    const progressNote = document.getElementById("dr24ProgressNote");
    progress.hidden = false;
    progress.dataset.state = state;
    progress.setAttribute("aria-busy", state === "active" ? "true" : "false");
    progressLabel.textContent = label;
    if (percent === null) {
      progressValue.textContent = state === "complete"
        ? "100%"
        : state === "error" ? "Failed" : "Waiting…";
      progressTrack.removeAttribute("aria-valuenow");
      progressTrack.setAttribute("aria-valuetext", state === "error"
        ? "Acquisition failed"
        : label + "; percentage unavailable");
      progressFill.style.width = state === "complete" ? "100%" : "";
      progressFill.classList.toggle("is-indeterminate", state === "active");
      progressNote.textContent = state === "error"
        ? "The acquisition stopped before a complete response was processed."
        : "The source does not report a measurable percentage yet.";
    } else {
      const safePercent = Math.max(0, Math.min(100, Math.round(percent)));
      progressValue.textContent = safePercent + "%";
      progressTrack.setAttribute("aria-valuenow", String(safePercent));
      progressTrack.setAttribute("aria-valuetext", label + " · " + safePercent + "%");
      progressFill.style.width = safePercent + "%";
      progressFill.classList.remove("is-indeterminate");
      progressNote.textContent = state === "complete"
        ? "DR24 response received and processed."
        : "Measured response bytes received.";
    }
  }
  function hideDr24Progress(targetSession = session) {
    if (targetSession) targetSession.progress = null;
    if (targetSession && targetSession !== desktopDr24Session) return;
    const progress = document.getElementById("dr24Progress");
    const progressFill = document.getElementById("dr24ProgressFill");
    if (progress) progress.hidden = true;
    if (progressFill) progressFill.classList.remove("is-indeterminate");
  }

  // Do not accept edits until the active workspace session has been resolved.
  // Otherwise the asynchronous restore can overwrite a user's newly typed OIDs.
  input.disabled = true;
  loadButton.disabled = true;
  exportButton.disabled = true;
  if (sampleButton) sampleButton.disabled = true;
  document.getElementById("dr24Status").textContent =
    "Restoring the active workspace session…";
  try {
    await syncDesktopDr24Session();
  } catch {
    activateDesktopDr24Session(null);
  }
  const session = desktopDr24Session;
  const savedFeatureReportList = document.getElementById("dr24SavedFeatureReportList");

  function renderSavedFeatureReports(items) {
    if (!savedFeatureReportList) return;
    if (!session || session !== desktopDr24Session || !desktopActiveWorkspaceId) {
      savedFeatureReportList.textContent = "Open a workspace to view saved feature reports.";
      return;
    }
    if (!Array.isArray(items) || items.length === 0) {
      savedFeatureReportList.textContent = "No saved DR24 feature reports in this workspace.";
      return;
    }
    savedFeatureReportList.innerHTML = items.map(item =>
      '<div class="saved-report-row">' +
        '<div><strong>OID ' + escapeHtml(item.objectid) + '</strong>' +
        '<small>' + escapeHtml(item.feature_schema_version || "Unknown schema") +
        ' · ' + escapeHtml(item.quality_policy || "No quality policy") +
        ' · ' + escapeHtml(item.saved_at_utc || "Unknown time") + '</small>' +
        '<small class="hash-value">Feature SHA-256 ' +
        escapeHtml(String(item.feature_output_sha256 || "").slice(0, 16)) +
        '… · File SHA-256 ' + escapeHtml(String(item.sha256 || "").slice(0, 16)) +
        '…</small></div>' +
        '<button class="secondary-button dr24-saved-report-download" type="button" data-file-name="' +
        escapeHtml(item.file_name || "") + '">Download JSON</button>' +
      '</div>'
    ).join("");
  }

  async function refreshSavedFeatureReports() {
    if (!session || session !== desktopDr24Session || !desktopActiveWorkspaceId) {
      renderSavedFeatureReports([]);
      return;
    }
    const workspaceId = desktopActiveWorkspaceId;
    try {
      const listing = await fetchJson(
        "/v1/workspaces/" + encodeURIComponent(workspaceId) + "/feature-reports"
      );
      if (session !== desktopDr24Session || desktopActiveWorkspaceId !== workspaceId) return;
      session.savedFeatureReports = Array.isArray(listing.items) ? listing.items : [];
      session.featureReportsLoaded = true;
      renderSavedFeatureReports(session.savedFeatureReports);
    } catch (error) {
      if (session === desktopDr24Session && desktopActiveWorkspaceId === workspaceId) {
        savedFeatureReportList.textContent =
          "Saved feature reports could not be loaded: " + (error.message || "API unavailable");
      }
    }
  }

  if (savedFeatureReportList) {
    savedFeatureReportList.addEventListener("click", async event => {
      const target = event.target instanceof Element
        ? event.target.closest(".dr24-saved-report-download") : null;
      if (!target) return;
      const fileName = target.dataset.fileName || "";
      const workspaceId = desktopActiveWorkspaceId;
      if (!workspaceId || session !== desktopDr24Session || !fileName) return;
      target.disabled = true;
      try {
        const report = await fetchJson(
          "/v1/workspaces/" + encodeURIComponent(workspaceId) +
          "/feature-reports/" + encodeURIComponent(fileName)
        );
        if (session !== desktopDr24Session || desktopActiveWorkspaceId !== workspaceId) {
          throw new Error("Workspace changed before the report download completed.");
        }
        const blob = new Blob(
          [JSON.stringify(report, null, 2) + "\\n"],
          { type: "application/json;charset=utf-8" }
        );
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = fileName;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
        setConnectionState("Saved feature report downloaded");
      } catch (error) {
        setConnectionState("Saved feature report download failed", false);
      } finally {
        target.disabled = false;
      }
    });
  }
  void refreshSavedFeatureReports();

  if (session?.progress) {
    const savedProgress = session.progress;
    setDr24Progress(savedProgress.label, savedProgress.percent, savedProgress.state, session);
  }
  let lastRawExport = session?.rawExport || null;
  const initialIds = params.get("objectids") || params.get("objectid") || "";
  input.value = session?.objectIds || initialIds;
  if (session?.resultsHtml) {
    document.getElementById("dr24Results").innerHTML = session.resultsHtml;
    document.getElementById("dr24Provenance").textContent = session.provenanceText;
    document.getElementById("dr24Status").textContent = session.statusText;
    translateDesktopText(document.getElementById("dr24Results"));
  } else {
    document.getElementById("dr24Status").textContent =
      session?.statusText || "No DR24 objects loaded.";
  }
  exportButton.disabled = !session?.rawExport;
  input.disabled = false;
  loadButton.disabled = false;
  if (sampleButton) sampleButton.disabled = false;
  input.addEventListener("input", () => {
    // Bind draft edits to the workspace session that hydrated this view.
    // The global active session can change after navigation.
    if (session) session.objectIds = input.value;
  });
  if (sampleButton) {
    sampleButton.addEventListener("click", () => {
      input.value = "264114400013085, 264214400000912";
      if (session) session.objectIds = input.value;
    });
  }

  function parseObjectIds(value) {
    const tokens = value.split(/[\s,;]+/).filter(Boolean);
    if (tokens.length < 1 || tokens.length > 10) {
      throw new Error("Enter between 1 and 10 object IDs.");
    }
    if (tokens.some(token => !/^[1-9][0-9]*$/.test(token))) {
      throw new Error("Every object ID must be a positive integer.");
    }
    const ids = tokens.map(Number);
    if (ids.some(id => !Number.isSafeInteger(id) || id <= 0)) {
      throw new Error("Every object ID must be a safe positive integer.");
    }
    if (new Set(ids).size !== ids.length) {
      throw new Error("Duplicate object IDs are not allowed.");
    }
    return ids;
  }

  function renderDr24FeatureReportMarkdown(result) {
    const features = result && result.features && typeof result.features === "object"
      ? result.features : {};
    const cell = value => String(value ?? "Not eligible")
      .replaceAll("|", "\\|")
      .replaceAll("\r", " ").replaceAll("\n", " ");
    const valueText = value =>
      typeof value === "number" && Number.isFinite(value)
        ? value.toPrecision(10) : "Not eligible";
    const filterName = ({1: "g", 2: "r", 3: "i"})[result?.filterid] || "unknown";
    const featureRows = Object.entries(features).map(([name, value]) =>
      "| " + cell(name) + " | " + cell(valueText(value)) + " |"
    );
    const provenance = {
      raw_acquisition_provenance: result?.observation_provenance || {},
      feature_analysis_provenance: {
        diagnostics: result?.diagnostics || {},
        feature_provenance: result?.feature_provenance || {}
      },
      execution_environment: result?.runtime_provenance || {}
    };
    return [
      "# ZTF DR24 Feature Analysis Report",
      "",
      "- Report schema: ztf-dr24-feature-report-v2",
      "- Source: " + cell(result?.source || "IRSA ZTF DR24 Lightcurves HATS"),
      "- Release: " + cell(result?.release || "DR24"),
      "- Object ID: " + cell(result?.objectid),
      "- Filter: " + cell(filterName),
      "- Field ID: " + cell(result?.fieldid),
      "- RCID: " + cell(result?.rcid),
      "- Feature schema: " + cell(result?.feature_schema_version),
      "- Classification status: " + cell(result?.classification_status || "NOT_EVALUATED"),
      "- Quality policy: " + cell(result?.diagnostics?.quality_policy),
      "- Raw epochs: " + cell(result?.raw_epoch_count),
      "- Selected epochs: " + cell(result?.selected_epoch_count),
      "- Input observation SHA-256: " + cell(result?.feature_provenance?.input_observation_sha256),
      "- Feature output SHA-256: " + cell(result?.feature_provenance?.feature_output_sha256),
      "",
      "## Feature values",
      "",
      "| Feature | Value |",
      "|---|---:|",
      ...featureRows,
      "",
      "## Data handling scopes",
      "",
      "- Raw acquisition: all source epochs remain preserved. No catflags mask is applied during acquisition.",
      "- Feature extraction: the selected quality policy is applied to a working copy. The raw payload is not modified.",
      "- Feature quality policy: " + cell(result?.diagnostics?.quality_policy),
      "- Feature quality definition: " + cell(result?.diagnostics?.quality_definition),
      "- Feature epochs selected: " + cell(result?.selected_epoch_count) + " of " + cell(result?.raw_epoch_count),
      "",
      "## Execution environment",
      "",
      "These runtime versions identify the environment that produced the exact feature-output hash.",
      "",
      "```json",
      JSON.stringify(provenance.execution_environment, null, 2),
      "```",
      "",
      "- The feature-output SHA-256 is an exact serialization hash. Platform-specific floating-point differences can change it; it is not a cross-platform numerical-equivalence test.",
      "",
      "## Provenance",
      "",
      "The JSON separates raw acquisition provenance, feature-analysis diagnostics and execution environment.",
      "",
      "```json",
      JSON.stringify(provenance, null, 2),
      "```",
      "",
      "## Limitations",
      "",
      "- Classification status is NOT_EVALUATED. No model was invoked.",
      "- This report covers one DR24 OID and its native filter only.",
      "- No cross-OID grouping, color correction, or time conversion was applied.",
      "- Feature values are experimental and are not validated model predictions.",
      ""
    ].join("\n");
  }

  function downloadDr24FeatureReport(result) {
    const objectid = Number(result?.objectid);
    if (!Number.isSafeInteger(objectid) || objectid <= 0) {
      throw new Error("A valid DR24 object ID is required for report export.");
    }
    const blob = new Blob(
      [renderDr24FeatureReportMarkdown(result)],
      { type: "text/markdown;charset=utf-8" }
    );
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "ztf-dr24-feature-report-" + objectid + ".md";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  }

  function renderFeatureResult(result) {
    const features = result && result.features && typeof result.features === "object"
      ? result.features : {};
    const rows = Object.entries(features).map(([name, value]) => {
      const display = typeof value === "number" && Number.isFinite(value)
        ? value.toPrecision(6) : "Not eligible";
      return "<tr><td>" + escapeHtml(name) + "</td><td>" +
        escapeHtml(display) + "</td></tr>";
    }).join("");
    const hash = result?.feature_provenance?.input_observation_sha256 || "unavailable";
    const outputHash = result?.feature_provenance?.feature_output_sha256 || "unavailable";
    const warnings = Array.isArray(result?.warnings) ? result.warnings : [];
    return [
      '<div class="metadata-grid">',
      '<div><span>Feature schema</span><strong>', escapeHtml(result?.feature_schema_version || "—"), '</strong></div>',
      '<div><span>Classification</span><strong>NOT EVALUATED</strong></div>',
      '<div><span>Quality policy</span><strong>', escapeHtml(result?.diagnostics?.quality_policy || "—"), '</strong></div>',
      '<div><span>Selected epochs</span><strong>', escapeHtml(result?.selected_epoch_count ?? "—"), '</strong></div>',
      '<div><span>Input SHA-256</span><strong class="hash-value">', escapeHtml(hash), '</strong></div>',
      '<div><span>Feature output SHA-256</span><strong class="hash-value">', escapeHtml(outputHash), '</strong></div>',
      '</div>',
      warnings.length ? '<p class="muted">' + escapeHtml(warnings.join(" ")) + '</p>' : '',
      '<div class="catalog-table-wrap"><table class="metadata"><thead><tr><th>Feature</th><th>Value</th></tr></thead><tbody>',
      rows || '<tr><td colspan="2">No features returned.</td></tr>',
      '</tbody></table></div>',
      '<details><summary>Feature QC and provenance diagnostics</summary><pre class="report-content">',
      escapeHtml(JSON.stringify({
        diagnostics: result?.diagnostics || {},
        feature_provenance: result?.feature_provenance || {},
        raw_acquisition_provenance: result?.observation_provenance || {},
        runtime_provenance: result?.runtime_provenance || {}
      }, null, 2)),
      '</pre></details>',
      '<p class="muted">Experimental DR24 features only. Null values are not imputed. No model inference or scientific classification was performed.</p>',
      (() => {
        const saved = session?.savedFeatureReports?.find(item =>
          Number(item.objectid) === Number(result?.objectid) &&
          item.feature_output_sha256 === outputHash
        );
        return '<div class="object-actions">' +
          '<button class="secondary-button dr24-feature-report-button" type="button" data-objectid="' +
          escapeHtml(result?.objectid ?? "") + '">Export Markdown report</button>' +
          '<button class="secondary-button dr24-save-feature-report-button" type="button" data-objectid="' +
          escapeHtml(result?.objectid ?? "") + '"' + (saved ? ' disabled' : '') + '>' +
          (saved ? 'Saved to workspace' : 'Save to workspace') + '</button></div>';
      })()
    ].join("");
  }

  function renderRecord(record, qc, summaryEntry, savedFeatureResult) {
    const oid = Number(record.objectid);
    const savedFeaturePolicy =
      savedFeatureResult?.diagnostics?.quality_policy ||
      desktopDr24Session?.featurePolicies?.[String(oid)] ||
      "strict_clean";
    const summary = summaryEntry && summaryEntry.summary ? summaryEntry.summary : {};
    const stat = (value, digits = 3) =>
      typeof value === "number" && Number.isFinite(value) ? value.toFixed(digits) : "—";
    const summaryPanel = [
      '<div class="panel-title" style="margin-top:18px">Descriptive time-series summary</div>',
      '<div class="panel-subtitle">Source-native descriptive statistics · not model features or classification</div>',
      '<div class="metadata-grid">',
      '<div><span>Finite HMJD/mag pairs</span><strong>', escapeHtml(summary.finite_hmjd_mag_pair_count ?? "—"), '</strong></div>',
      '<div><span>HMJD span (days)</span><strong>', escapeHtml(stat(summary.hmjd_span_days, 2)), '</strong></div>',
      '<div><span>Median sampling interval (days)</span><strong>', escapeHtml(stat(summary.median_sampling_interval_days, 3)), '</strong></div>',
      '<div><span>Median magnitude</span><strong>', escapeHtml(stat(summary.mag_median, 3)), '</strong></div>',
      '<div><span>Magnitude P05–P95 range</span><strong>', escapeHtml(stat(summary.mag_p05, 3)), ' – ', escapeHtml(stat(summary.mag_p95, 3)), '</strong></div>',
      '<div><span>Median non-negative magerr</span><strong>', escapeHtml(stat(summary.magerr_median, 4)), '</strong></div>',
      '</div>',
      '<p class="muted">All finite HMJD/magnitude pairs are included, regardless of catflags. This descriptive summary does not filter epochs, convert time or photometry, group OIDs, or perform inference. Use the separate feature action below to calculate experimental features.</p>'
    ].join("");
    const filterName = ({1:"g",2:"r",3:"i"})[record.filterid] || "unknown";
    const epochs = Array.isArray(record.epochs) ? record.epochs : [];
    // Keep missing or non-numeric source values out of the chart. In particular,
    // Number(null) is zero and must not turn a missing HMJD/magnitude into a point.
    const points = epochs.filter(epoch =>
      typeof epoch.hmjd === "number" && Number.isFinite(epoch.hmjd) &&
      typeof epoch.mag === "number" && Number.isFinite(epoch.mag)
    ).map(epoch => ({
      x: epoch.hmjd,
      y: epoch.mag,
      magerr: epoch.magerr,
      flags: epoch.catflags
    }));
    let chart = "";
    if (points.length) {
      let xmin = Infinity, xmax = -Infinity, ymin = Infinity, ymax = -Infinity;
      for (const point of points) {
        xmin = Math.min(xmin, point.x);
        xmax = Math.max(xmax, point.x);
        const hasError = typeof point.magerr === "number" &&
          Number.isFinite(point.magerr) && point.magerr >= 0;
        const error = hasError ? point.magerr : 0;
        ymin = Math.min(ymin, point.y - error);
        ymax = Math.max(ymax, point.y + error);
      }
      const xspan = xmax - xmin || 1, yspan = ymax - ymin || 1;
      const errorBars = points.map(point => {
        if (typeof point.magerr !== "number" ||
            !Number.isFinite(point.magerr) || point.magerr < 0) return "";
        const x = 35 + ((point.x - xmin) / xspan) * 830;
        const y1 = 18 + ((point.y - point.magerr - ymin) / yspan) * 235;
        const y2 = 18 + ((point.y + point.magerr - ymin) / yspan) * 235;
        return '<line class="dr24-error-bar" x1="' + x.toFixed(2) +
          '" x2="' + x.toFixed(2) + '" y1="' + y1.toFixed(2) +
          '" y2="' + y2.toFixed(2) +
          '" stroke="#aebdce" stroke-width="1.5"><title>magerr ' +
          escapeHtml(point.magerr) + '</title></line>';
      }).join("");
      const circles = points.map(point => {
        const x = 35 + ((point.x - xmin) / xspan) * 830;
        const y = 18 + ((point.y - ymin) / yspan) * 235;
        const flagsKnown = typeof point.flags === "number" &&
          Number.isInteger(point.flags) && point.flags >= 0;
        const flagged = flagsKnown && (point.flags & 32768) !== 0;
        const fill = !flagsKnown ? "#9aa4b2" : (flagged ? "#e0a34a" : "#55b8df");
        return '<circle cx="' + x.toFixed(2) + '" cy="' + y.toFixed(2) +
          '" r="3" fill="' + fill + '" fill-opacity="0.85"><title>HMJD ' +
          escapeHtml(point.x) + ', mag ' + escapeHtml(point.y) +
          ', magerr ' + escapeHtml(point.magerr) + ', catflags ' +
          escapeHtml(point.flags) + '</title></circle>';
      }).join("");
      chart = '<div class="chart" style="margin-top:12px"><svg viewBox="0 0 900 280" ' +
        'preserveAspectRatio="none" role="img" aria-label="DR24 light curve for OID ' +
        oid + '"><g class="grid-lines"><line x1="0" y1="55" x2="900" y2="55"/>' +
        '<line x1="0" y1="110" x2="900" y2="110"/><line x1="0" y1="165" x2="900" y2="165"/>' +
        '<line x1="0" y1="220" x2="900" y2="220"/></g>' +
        errorBars + circles + '</svg>' +
        '<div class="axis-label x">HMJD (HJD − 2400000.5) →</div>' +
        '<div class="axis-label y">mag</div></div>';
    } else {
      chart = '<p class="muted">No finite numeric HMJD/magnitude pairs are available to plot. Raw rows remain available below and in the JSON export.</p>';
    }
    const tableRows = epochs.slice(0, 50).map(epoch =>
      "<tr><td>" + escapeHtml(epoch.hmjd) + "</td><td>" + escapeHtml(epoch.mag) +
      "</td><td>" + escapeHtml(epoch.magerr) + "</td><td>" + escapeHtml(epoch.clrcoeff) +
      "</td><td>" + escapeHtml(epoch.catflags) + "</td></tr>"
    ).join("");
    const qcText = qc ? JSON.stringify(qc, null, 2) :
      "No server-side QC assessment was returned. Raw epochs are still preserved.";
    return [
      '<section class="panel"><div class="panel-header"><div><div class="panel-title">OID ',
      escapeHtml(oid), ' · filter ', escapeHtml(filterName), '</div>',
      '<div class="panel-subtitle">Field ', escapeHtml(record.fieldid),
      ' · rcid ', escapeHtml(record.rcid), ' · epochs ', epochs.length,
      ' / catalog ', escapeHtml(record.catalog_nepochs),
      ' · payload SHA-256 ', escapeHtml(record.payload_sha256), '</div></div></div>',
      '<div class="panel-subtitle">Time: HMJD · native ZTF magnitude · vertical bars: reported magerr · no cross-OID grouping</div>',
      chart,
      summaryPanel,
      '<div class="panel-title" style="margin-top:18px">Raw epoch records (first 50)</div>',
      '<div class="catalog-table-wrap"><table class="metadata"><thead><tr><th>HMJD</th><th>mag</th>',
      '<th>magerr</th><th>clrcoeff</th><th>catflags</th></tr></thead><tbody>',
      tableRows || '<tr><td colspan="5">No epochs in payload.</td></tr>',
      '</tbody></table></div>',
      '<div class="panel-title" style="margin-top:18px">Raw-preserving QC assessment</div>',
      '<pre class="report-content">', escapeHtml(qcText), '</pre>',
      '<div class="panel-title" style="margin-top:18px">Experimental DR24 feature analysis</div>',
      '<div class="panel-subtitle">Single OID and filter only · source-native HMJD and magnitude · no v0.2 model compatibility</div>',
      '<div style="display:flex;gap:12px;align-items:end;flex-wrap:wrap;padding:10px 0">',
      '<label for="dr24FeaturePolicy-', oid, '">Quality policy</label>',
      '<select id="dr24FeaturePolicy-', oid, '" class="dr24-feature-policy">', 
       '<option value="strict_clean"', savedFeaturePolicy === "strict_clean" ? " selected" : "", '>Strict clean (catflags = 0)</option>',
       '<option value="likely_usable"', savedFeaturePolicy === "likely_usable" ? " selected" : "", '>Likely usable (catflags < 32768)</option>',
       '</select>',
      '<button class="secondary-button dr24-feature-button" type="button" data-objectid="', oid, '">Compute experimental features</button>',
      '</div>',
      '<div id="dr24FeatureResult-', oid, '" class="dr24-feature-result">',
      savedFeatureResult ? renderFeatureResult(savedFeatureResult) : '<p class="muted">Not computed. Classification is not evaluated by this action.</p>',
      '</div></section>'
    ].join("");
  }

  const dr24ResultsContainer = document.getElementById("dr24Results");
  dr24ResultsContainer.addEventListener("change", event => {
    const select = event.target instanceof HTMLSelectElement
      ? event.target.closest(".dr24-feature-policy") : null;
    if (!select) return;
    const recordPanel = select.closest(".panel");
    const featureButton = recordPanel?.querySelector(".dr24-feature-button");
    const objectid = Number(featureButton?.dataset.objectid);
    const targetSession = desktopDr24Session;
    if (!Number.isSafeInteger(objectid) || objectid <= 0 || !targetSession) return;
    targetSession.featurePolicies = targetSession.featurePolicies || {};
    targetSession.featurePolicies[String(objectid)] = select.value;
    for (const option of select.options) {
      if (option.value === select.value) option.setAttribute("selected", "");
      else option.removeAttribute("selected");
    }
    targetSession.resultsHtml = dr24ResultsContainer.innerHTML;
  });
  dr24ResultsContainer.addEventListener("click", async event => {
    const saveTarget = event.target instanceof Element
      ? event.target.closest(".dr24-save-feature-report-button") : null;
    if (saveTarget) {
      const objectid = Number(saveTarget.dataset.objectid);
      const targetSession = desktopDr24Session;
      const result = targetSession?.featureResults?.[String(objectid)];
      const targetWorkspaceId = desktopActiveWorkspaceId;
      if (!Number.isSafeInteger(objectid) || objectid <= 0 ||
          !result || !targetWorkspaceId || targetSession !== session) {
        setConnectionState("Feature report cannot be saved without its active workspace and result", false);
        return;
      }
      const existing = targetSession.savedFeatureReports?.find(item =>
        Number(item.objectid) === objectid &&
        item.feature_output_sha256 === result.feature_provenance?.feature_output_sha256
      );
      if (existing) {
        saveTarget.textContent = "Saved to workspace";
        saveTarget.disabled = true;
        setConnectionState("This feature report is already saved in the workspace");
        return;
      }
      saveTarget.disabled = true;
      saveTarget.textContent = "Saving…";
      try {
        const activeWorkspace = await fetchJson("/v1/workspaces/active");
        if (!activeWorkspace.workspace ||
            activeWorkspace.workspace.workspace_id !== targetWorkspaceId ||
            desktopActiveWorkspaceId !== targetWorkspaceId ||
            desktopDr24Session !== targetSession) {
          throw new Error("Workspace changed. No feature report was saved.");
        }
        const metadata = await fetchJson(
          "/v1/workspaces/" + encodeURIComponent(targetWorkspaceId) + "/feature-reports",
          {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(result)
          }
        );
        if (desktopActiveWorkspaceId !== targetWorkspaceId ||
            desktopDr24Session !== targetSession) {
          throw new Error("Workspace changed after the report was saved.");
        }
        targetSession.savedFeatureReports = [
          metadata,
          ...(targetSession.savedFeatureReports || []).filter(item =>
            !(Number(item.objectid) === objectid &&
              item.feature_output_sha256 === metadata.feature_output_sha256)
          )
        ];
        await refreshSavedFeatureReports();
        const recordPanel = saveTarget.closest(".panel");
        const resultBox = recordPanel?.querySelector(".dr24-feature-result");
        if (resultBox?.isConnected) {
          resultBox.innerHTML = renderFeatureResult(result);
        }
        setConnectionState(
          "Feature report saved · SHA-256 " + String(metadata.sha256 || "").slice(0, 12)
        );
      } catch (error) {
        saveTarget.disabled = false;
        saveTarget.textContent = "Save to workspace";
        setConnectionState(
          "Feature report save failed: " + (error.message || "workspace API unavailable"),
          false
        );
      }
      return;
    }
    const reportTarget = event.target instanceof Element
      ? event.target.closest(".dr24-feature-report-button") : null;
    if (reportTarget) {
      const objectid = Number(reportTarget.dataset.objectid);
      const targetSession = desktopDr24Session;
      const result = targetSession?.featureResults?.[String(objectid)];
      if (!Number.isSafeInteger(objectid) || objectid <= 0 ||
          !result || targetSession !== session) {
        setConnectionState("Feature report is not available in the active workspace", false);
        return;
      }
      try {
        downloadDr24FeatureReport(result);
        setConnectionState("Feature report downloaded");
      } catch (error) {
        setConnectionState("Feature report export failed", false);
      }
      return;
    }
    const target = event.target instanceof Element
      ? event.target.closest(".dr24-feature-button") : null;
    if (!target) return;
    const objectid = Number(target.dataset.objectid);
    const controlRow = target.parentElement;
    const policySelect = controlRow?.querySelector(".dr24-feature-policy");
    const recordPanel = target.closest(".panel");
    const resultBox = recordPanel?.querySelector(".dr24-feature-result");
    const targetWorkspaceId = desktopActiveWorkspaceId;
    const targetSession = session;
    if (!Number.isSafeInteger(objectid) || objectid <= 0 || !resultBox) return;
    if (!targetWorkspaceId || !targetSession ||
        targetSession !== desktopDr24Session) {
      resultBox.textContent = "Open a workspace before running DR24 feature analysis.";
      return;
    }
    const qualityPolicy =
      policySelect?.value ||
      targetSession.featurePolicies?.[String(objectid)] ||
      "strict_clean";
    targetSession.featurePolicies = targetSession.featurePolicies || {};
    targetSession.featurePolicies[String(objectid)] = qualityPolicy;
    if (policySelect) {
      for (const option of policySelect.options) {
        if (option.value === qualityPolicy) option.setAttribute("selected", "");
        else option.removeAttribute("selected");
      }
      targetSession.resultsHtml = dr24ResultsContainer.innerHTML;
    }
    target.disabled = true;
    target.textContent = "Computing…";
    try {
      const activeWorkspace = await fetchJson("/v1/workspaces/active");
      if (!activeWorkspace.workspace ||
          activeWorkspace.workspace.workspace_id !== targetWorkspaceId ||
          desktopActiveWorkspaceId !== targetWorkspaceId ||
          desktopDr24Session !== targetSession) {
        throw new Error("Workspace changed. No DR24 feature request was sent.");
      }
      const result = await fetchJson(
        "/v1/dr24/objects/" + encodeURIComponent(objectid) +
        "/features?quality_policy=" + encodeURIComponent(qualityPolicy),
        { method: "POST" }
      );
      targetSession.featureResults = targetSession.featureResults || {};
      targetSession.featureResults[String(objectid)] = result;
      const renderedFeature = renderFeatureResult(result);
      const cachedResults = document.createElement("div");
      cachedResults.innerHTML = targetSession.resultsHtml || "";
      const cachedResultBox = cachedResults.querySelector(
        "#dr24FeatureResult-" + objectid
      );
      if (cachedResultBox) {
        cachedResultBox.innerHTML = renderedFeature;
        targetSession.resultsHtml = cachedResults.innerHTML;
      }
      const completedStatus =
        "Experimental DR24 features computed for OID " + objectid +
        ". Classification was not evaluated.";
      targetSession.statusText = completedStatus;
      if (desktopActiveWorkspaceId === targetWorkspaceId &&
          desktopDr24Session === targetSession &&
          resultBox.isConnected) {
        resultBox.innerHTML = renderedFeature;
        targetSession.resultsHtml = dr24ResultsContainer.innerHTML;
        const currentStatus = document.getElementById("dr24Status");
        if (currentStatus) currentStatus.textContent = completedStatus;
      }
    } catch (error) {
      const failureText =
        "DR24 feature analysis failed. No alternate source was used: " +
        (error.message || "DR24 feature analysis failed.");
      targetSession.statusText = failureText;
      const cachedResults = document.createElement("div");
      cachedResults.innerHTML = targetSession.resultsHtml || "";
      const cachedResultBox = cachedResults.querySelector(
        "#dr24FeatureResult-" + objectid
      );
      if (cachedResultBox) {
        cachedResultBox.innerHTML = '<p class="muted">' +
          escapeHtml(failureText) + '</p>';
        targetSession.resultsHtml = cachedResults.innerHTML;
      }
      if (desktopActiveWorkspaceId === targetWorkspaceId &&
          desktopDr24Session === targetSession &&
          resultBox.isConnected) {
        resultBox.innerHTML = '<p class="muted">' +
          escapeHtml(failureText) + '</p>';
        targetSession.resultsHtml = dr24ResultsContainer.innerHTML;
      }
    } finally {
      if (target.isConnected) {
        target.disabled = false;
        target.textContent = "Compute experimental features";
        if (desktopActiveWorkspaceId === targetWorkspaceId &&
            desktopDr24Session === targetSession) {
          targetSession.resultsHtml = dr24ResultsContainer.innerHTML;
        }
      }
    }
  });

  async function loadRaw() {
    let objectids;
    try {
      objectids = parseObjectIds(input.value.trim());
    } catch (error) {
      document.getElementById("dr24Status").textContent = desktopTranslate(error.message);
      return;
    }
    // Capture the initiating workspace and its session before the first await.
    // A navigation or workspace switch must not redirect this request.
    const targetWorkspaceId = desktopActiveWorkspaceId;
    const targetSession = session;
    const requestedInputText = input.value;
    if (targetSession) targetSession.objectIds = requestedInputText;
    loadButton.disabled = true;
    let activeWorkspace;
    try {
      activeWorkspace = await fetchJson("/v1/workspaces/active");
    } catch (error) {
      document.getElementById("dr24Results").innerHTML =
        '<section class="panel muted">Workspace status is unavailable. No DR24 request was sent.</section>';
      document.getElementById("dr24Provenance").textContent =
        "NOT RUN — active workspace status could not be verified.";
      document.getElementById("dr24Status").textContent =
        "Unable to verify an active workspace. DR24 request was not sent: " +
        (error.message || "workspace service unavailable");
      setConnectionState("Workspace check unavailable", false);
      loadButton.disabled = false;
      return;
    }
    if (!activeWorkspace.workspace) {
      document.getElementById("dr24Results").innerHTML =
        '<section class="panel muted">No acquisition was attempted. Create or open a workspace, then retry the DR24 request.</section>';
      document.getElementById("dr24Provenance").textContent =
        "NOT RUN — no active workspace. No DR24 request was sent.";
      document.getElementById("dr24Status").textContent =
        "Create or open a workspace before requesting DR24 data.";
      setConnectionState("Local API online", true);
      loadButton.disabled = false;
      return;
    }
    const currentWorkspaceId = activeWorkspace.workspace.workspace_id;
    if (!targetWorkspaceId || currentWorkspaceId !== targetWorkspaceId ||
        targetSession !== desktopDr24Sessions.get(targetWorkspaceId)) {
      document.getElementById("dr24Status").textContent =
        "Workspace changed before the DR24 request started. No request was sent; reopen the intended workspace and retry.";
      loadButton.disabled = false;
      return;
    }
    // The request remains bound to the session captured before the first await.
    // Do not resolve its owner from mutable global state after asynchronous work.
    let operationId = null;
    try {
      operationId = crypto.randomUUID().replace(/-/g, "");
      await fetchJson("/v1/workspaces/operations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          operation_id: operationId,
          workspace_id: targetWorkspaceId,
          operation_type: "DR24_BATCH_QUERY",
          source: "ztf_dr24_hats",
          status: "RUNNING",
          requested_oids: objectids
        })
      });
      document.getElementById("dr24Status").textContent =
        desktopTranslate("Querying indexed DR24 source for ") + objectids.length +
        desktopTranslate(" OID(s)…");
      setDr24Progress("Querying the indexed DR24 source…", null, "active", targetSession);
      const payload = await fetchJsonWithProgress("/v1/dr24/lightcurves", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ objectids })
      }, (percent, label) => setDr24Progress(label, percent, "active", targetSession));
      setDr24Progress("Validating the DR24 response and provenance…", null, "active", targetSession);
      const records = Array.isArray(payload.records) ? payload.records : [];
      const qcByOid = new Map((payload.qc_assessments || []).map(item =>
        [String(item.objectid), item]
      ));
      const summaryItems = payload.descriptive_summaries?.summaries || [];
      const summaryByOid = new Map(summaryItems.map(item =>
        [String(item.objectid), item]
      ));
      const provenance = payload.provenance || {};
      await fetchJson("/v1/workspaces/operations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          operation_id: operationId,
          workspace_id: targetWorkspaceId,
          operation_type: "DR24_BATCH_QUERY",
          source: "ztf_dr24_hats",
          status: "SUCCEEDED",
          requested_oids: objectids,
          returned_oids: provenance.returned_oids || [],
          missing_oids: provenance.missing_oids || [],
          payload_sha256_by_oid: provenance.payload_sha256 || {}
        })
      });
      if (targetSession) targetSession.featureResults = {};
      const rendered = records.map(record =>
        renderRecord(
          record,
          qcByOid.get(String(record.objectid)),
          summaryByOid.get(String(record.objectid)),
          targetSession?.featureResults?.[String(record.objectid)] || null
        )
      );
      const resultsHtml = rendered.join("") ||
        '<section class="panel muted">No catalog rows were returned. No alternate source was used.</section>';
      const missing = provenance.missing_oids || [];
      const returned = provenance.returned_oids || records.map(record => record.objectid);
      const statusText =
        "Raw DR24 response received. Requested " + objectids.length +
        " · returned " + returned.length + " · missing " + missing.length +
        ". No feature generation or inference was performed.";
      const hasReturnedRecords = records.length > 0 && returned.length > 0;
      lastRawExport = hasReturnedRecords ? {
        export_schema_version: "ztf-dr24-raw-export-v0.3",
        exported_at_utc: new Date().toISOString(),
        source_payload: payload,
        interpretation: "Raw source payload preserved. QC is diagnostic only; no epochs were filtered or grouped."
      } : null;

      // Persist the completed request to its captured workspace session first.
      if (targetSession) {
        targetSession.payload = payload;
        targetSession.payloadObjectIds = objectids.join(", ");
        targetSession.rawExport = lastRawExport;
        targetSession.rawExportPersisted = false;
        targetSession.resultsHtml = resultsHtml;
        targetSession.provenanceText = JSON.stringify(provenance, null, 2);
        targetSession.statusText = statusText;
        targetSession.lastAttemptFailure = null;
      }

      // Update the visible page only when the initiating workspace is still active.
      if (desktopActiveWorkspaceId !== targetWorkspaceId ||
          desktopDr24Session !== targetSession) return;
      desktopDr24Payload = payload;
      desktopRawExport = lastRawExport;
      desktopRawExportPersisted = false;
      const currentResults = document.getElementById("dr24Results");
      const currentProvenance = document.getElementById("dr24Provenance");
      const currentStatus = document.getElementById("dr24Status");
      const currentExportButton = document.getElementById("dr24ExportButton");
      if (currentResults) {
        currentResults.innerHTML = resultsHtml;
        translateDesktopText(currentResults);
      }
      if (currentProvenance) currentProvenance.textContent = JSON.stringify(provenance, null, 2);
      if (currentStatus) {
        currentStatus.textContent = statusText;
        translateDesktopText(currentStatus);
      }
      if (currentExportButton) currentExportButton.disabled = !hasReturnedRecords;
      setConnectionState(hasReturnedRecords
        ? "DR24 raw data loaded"
        : "DR24 query returned no records", hasReturnedRecords);
      setDr24Progress(hasReturnedRecords ? "DR24 acquisition complete" : "No DR24 records returned", 100, "complete", targetSession);
    } catch (error) {
      if (operationId) {
        try {
          await fetchJson("/v1/workspaces/operations", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              operation_id: operationId,
              workspace_id: targetWorkspaceId,
          operation_type: "DR24_BATCH_QUERY",
              source: "ztf_dr24_hats",
              status: "FAILED",
              requested_oids: objectids,
              returned_oids: [],
              missing_oids: [],
              payload_sha256_by_oid: {},
              error_code: error.code || "dr24_acquisition_failed",
              error_message: error.message || "DR24 acquisition failed. No alternate source was used."
            })
          });
        } catch {
          // Preserve the original acquisition error; the workspace status remains visible.
        }
      }
      const requestId = error.requestId || null;
      const failure = {
        status: "FAILED",
        source: "IRSA ZTF DR24 Lightcurves HATS",
        requested_oids: objectids,
        returned_oids: [],
        missing_oids: null,
        error: {
          http_status: error.status || null,
          code: error.code || "dr24_acquisition_failed",
          message: error.message || "DR24 acquisition failed. No alternate source was used.",
          request_id: requestId
        },
        interpretation: "Acquisition failed before the returned OID set could be established. Missing OIDs are unknown; no alternate source was used."
      };
      const failureStatus =
        "Latest DR24 acquisition failed (" + (error.status ? "HTTP " + error.status + " · " : "") +
        (error.code || "unknown error") + "). No alternate source was used." +
        (requestId ? " Diagnostic ID: " + requestId + "." : "") +
        (targetSession?.payload
          ? " Previous successful result for OIDs " + (targetSession.payloadObjectIds || "unknown") + " remains available."
          : "") +
        " See %LOCALAPPDATA%\\ZTFClassifier\\logs\\desktop.log for the underlying error.";
      if (targetSession) {
        targetSession.lastAttemptFailure = failure;
        targetSession.statusText = failureStatus;
        if (!targetSession.payload) {
          targetSession.resultsHtml =
            '<section class="panel"><strong>DR24 acquisition failed.</strong><p class="muted">No alternate source was used. The request did not establish whether any requested OID is missing.</p></section>';
          targetSession.provenanceText = JSON.stringify(failure, null, 2);
        }
      }
      if (desktopActiveWorkspaceId === targetWorkspaceId &&
          desktopDr24Session === targetSession) {
        const currentResults = document.getElementById("dr24Results");
        const currentProvenance = document.getElementById("dr24Provenance");
        const currentStatus = document.getElementById("dr24Status");
        const currentExportButton = document.getElementById("dr24ExportButton");
        if (!targetSession?.payload) {
          if (currentResults) currentResults.innerHTML = targetSession?.resultsHtml || "";
          if (currentProvenance) currentProvenance.textContent = targetSession?.provenanceText || JSON.stringify(failure, null, 2);
        }
        if (currentStatus) currentStatus.textContent = failureStatus;
        if (currentExportButton) currentExportButton.disabled = !targetSession?.rawExport;
      }
      setConnectionState("DR24 acquisition failed", false);
      setDr24Progress("DR24 acquisition failed", null, "error", targetSession);
    } finally {
      loadButton.disabled = false;
    }
  }

  loadButton.addEventListener("click", loadRaw);
  exportButton.addEventListener("click", downloadDesktopRawExport);
  if (initialIds && !session?.payload) await loadRaw();
}
async function showView(view, options = {}) {
  if (view !== "desktop-home" && systemCoreRefreshTimer !== null) {
    window.clearTimeout(systemCoreRefreshTimer);
    systemCoreRefreshTimer = null;
  }
  document.querySelectorAll(".nav-item").forEach(item => item.classList.remove("active"));
  const active = document.querySelector('.nav-item[data-view="' + view + '"]');
  if (active) active.classList.add("active");
  if (view === "desktop-home") return renderDesktopHome();
  if (view === "sources") return renderDesktopSources();
  if (view === "workspaces") return renderDesktopWorkspaces();
  if (view === "desktop-provenance") return renderDesktopProvenance();
  if (view === "desktop-export") return renderDesktopExport();
  if (view === "desktop-settings") return renderDesktopSettings();
  if (view === "desktop-help") return renderDesktopHelp();
  if (view === "dr24") return loadDR24Explorer();
  if (view === "overview") {
    mainCanvas.innerHTML = overviewMarkup;
    bindOverviewActions();
    setViewHeading(view);
    const selectedResult = options.result;
    if (selectedResult) {
      state.oid = selectedResult.oid || state.oid;
      state.survey = selectedResult.survey || state.survey;
      renderResult(selectedResult);
      setConnectionState("Saved result loaded", true);
    } else {
      await loadObject();
    }
    return;
  }
  if (view === "catalog") return loadCatalog();
  if (view === "batch") return loadBatchJobs();
  if (view === "reports") return loadReportView();
  if (view === "validation") return loadValidationDashboard();
  if (!state.result && state.oid) await loadObject();
  renderAnalysisModule(view);
}

document.querySelectorAll(".nav-item").forEach(button => {
  button.addEventListener("click", () => showView(button.dataset.view));
});

if (desktopMode) {
  document.title = "ZTF Classifier — Scientific Mission Control";
  document.querySelector(".brand-name").textContent = "ZTF CLASSIFIER";
  document.querySelector(".brand-product").textContent = "Scientific Mission Control";
  document.querySelector(".connection-state").setAttribute("aria-label", "Local service status");
  document.querySelector(".icon-button").setAttribute("aria-label", "Display settings");
  const sectionLabels = document.querySelectorAll(".sidebar .section-label");
  if (sectionLabels[0]) sectionLabels[0].textContent = "MISSION CONTROL";
  if (sectionLabels[1]) sectionLabels[1].hidden = true;
  const desktopViews = new Set([
    "dr24",
    "desktop-home",
    "workspaces",
    "sources",
    "desktop-provenance",
    "desktop-export",
    "desktop-settings",
    "desktop-help",
    "validation",
    "catalog",
    "batch",
  ]);
  const desktopLabels = {
    "desktop-home": "Overview",
    "dr24": "DR24 Explorer",
    "workspaces": "Workspaces",
    "sources": "Data Sources",
    "desktop-provenance": "Provenance",
    "desktop-export": "Reports & Exports",
    "validation": "Scientific Validation",
    "catalog": "Result Catalog",
    "batch": "Analysis Jobs",
    "desktop-settings": "Settings",
    "desktop-help": "Help"
  };
  const desktopSymbols = {
    "desktop-home": "⌂",
    "dr24": "⌁",
    "workspaces": "▣",
    "sources": "◉",
    "desktop-provenance": "◇",
    "desktop-export": "▤",
    "validation": "⚑",
    "catalog": "▦",
    "batch": "◷",
    "desktop-settings": "⚙",
    "desktop-help": "?"
  };
  document.querySelectorAll(".nav-item").forEach(button => {
    button.hidden = !desktopViews.has(button.dataset.view);
    if (desktopLabels[button.dataset.view]) {
      button.textContent = desktopLabels[button.dataset.view];
      const symbol = document.createElement("span");
      symbol.className = "nav-symbol";
      symbol.setAttribute("aria-hidden", "true");
      symbol.textContent = desktopSymbols[button.dataset.view] || "·";
      button.prepend(symbol);
    }
  });
  const desktopNavigationOrder = [
    "desktop-home",
    "workspaces",
    "dr24",
    "catalog",
    "batch",
    "sources",
    "desktop-provenance",
    "validation",
    "desktop-export",
    "desktop-settings",
    "desktop-help",
  ];
  let navigationAnchor = sectionLabels[0];
  for (const view of desktopNavigationOrder) {
    const item = document.querySelector('.nav-item[data-view="' + view + '"]');
    if (item) {
      navigationAnchor.after(item);
      navigationAnchor = item;
    }
  }
  document.querySelectorAll(".desktop-only").forEach(button => { button.hidden = false; });
  document.querySelector(".sidebar-footer").hidden = true;
  document.querySelector(".inspector").hidden = true;
  document.querySelector(".object-actions").hidden = true;
  translateDesktopText(document);
  void showView("desktop-home");
} else {
  bindOverviewActions();
  loadObject();
}