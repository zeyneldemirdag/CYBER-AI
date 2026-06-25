const DATA_ROOT = "demo_data/decision_router/";

const files = {
  summary: "router_summary.json",
  metrics: "router_metrics.json",
  comparison: "model_comparison.json",
  agreement: "model_agreement_summary.json",
  disagreement: "model_disagreement_cases.json",
  high: "high_confidence_cases.json",
  uncertain: "uncertain_cases.json",
  cards: "soc_decision_cards.json",
  confidence: "confidence_distribution.json",
  routing: "routing_distribution.json",
  limitations: "limitations.json",
};

let state = {};

document.addEventListener("DOMContentLoaded", async () => {
  state = await loadAll();
  render();
  ["confidenceFilter", "signalFilter", "reviewFilter"].forEach((id) => {
    const element = document.getElementById(id);
    if (element) element.addEventListener("change", renderTables);
  });
});

async function loadAll() {
  const entries = await Promise.all(
    Object.entries(files).map(async ([key, filename]) => [key, await loadJson(DATA_ROOT + filename)])
  );
  return Object.fromEntries(entries);
}

async function loadJson(path) {
  try {
    const response = await fetch(path);
    if (!response.ok) return null;
    return await response.json();
  } catch {
    return null;
  }
}

function render() {
  renderSummary();
  renderComparison();
  renderAgreement();
  renderDistribution("confidenceDistribution", state.confidence || {});
  populateFilters();
  renderTables();
  renderCards();
}

function renderSummary() {
  const summary = state.summary || {};
  const items = [
    ["Predictions", summary.predictions_loaded],
    ["Experiments", Array.isArray(summary.experiments_loaded) ? summary.experiments_loaded.length : "n/a"],
    ["Router F1", fmt(summary.router_f1)],
    ["Best Single F1", fmt(summary.best_single_model_f1)],
    ["F1 Gain", fmt(summary.router_gain_over_best_single_f1)],
    ["High-Confidence Precision", fmt(summary.high_confidence_precision)],
    ["Abstention Rate", fmt(summary.abstention_rate)],
  ];
  document.getElementById("routerSummaryCards").innerHTML = items.map(metricCard).join("");
}

function renderComparison() {
  const rows = Array.isArray(state.comparison) ? state.comparison : [];
  renderTable("modelComparisonTable", rows, ["model_name", "f1", "precision", "recall", "pr_auc", "brier_score", "ece"]);
}

function renderAgreement() {
  const agreement = state.agreement || {};
  const items = [
    ["Total", agreement.total],
    ["All Agree", agreement.all_agree],
    ["Partial Disagreement", agreement.partial_disagreement],
    ["High Disagreement", agreement.high_disagreement],
    ["Uncertain Cases", agreement.uncertain_cases],
  ];
  document.getElementById("agreementCards").innerHTML = items.map(metricCard).join("");
}

function renderTables() {
  renderTable("highConfidenceTable", filterRows(state.high || []), ["event_index", "routed_probability", "selected_signal", "confidence_level", "route_reason"]);
  renderTable("uncertainTable", filterRows(state.uncertain || []), ["event_index", "uncertainty_reasons", "analyst_review_required", "selected_signal"]);
  renderTable("disagreementTable", state.disagreement || [], ["event_index", "probability_spread", "disagreement_level", "disagreement_reason", "selected_signal"]);
}

function renderCards() {
  const cards = Array.isArray(state.cards) ? state.cards.slice(0, 10) : [];
  const target = document.getElementById("decisionCards");
  if (!cards.length) {
    target.innerHTML = unavailable("SOC decision cards");
    return;
  }
  target.innerHTML = cards
    .map((card) => `
      <article class="decision-card">
        <h3>Event ${escapeHtml(card.event_id ?? "unknown")}</h3>
        <span class="badge confidence-${escapeHtml(card.confidence_level || "unknown")}">${escapeHtml(card.confidence_level || "unknown")}</span>
        <p><strong>Risk:</strong> ${fmt(card.routed_risk_probability)} · <strong>Signal:</strong> ${escapeHtml(card.selected_signal || "unknown")}</p>
        <p><strong>Agreement:</strong> ${escapeHtml(card.model_agreement_summary || "n/a")}</p>
        <p><strong>Why:</strong> ${escapeHtml(card.why_selected || "n/a")}</p>
        <p><strong>Uncertainty:</strong> ${escapeHtml(card.uncertainty_reasons || "n/a")}</p>
        <p><strong>Prohibited claims:</strong> ${escapeHtml(card.prohibited_claims || "")}</p>
      </article>
    `)
    .join("");
}

function populateFilters() {
  fillSelect("confidenceFilter", Object.keys(state.confidence || {}));
  fillSelect("signalFilter", Object.keys(state.routing || {}));
}

function fillSelect(id, values) {
  const select = document.getElementById(id);
  const current = select.value;
  select.innerHTML = '<option value="">All</option>' + values.map((value) => `<option value="${escapeHtml(value)}">${escapeHtml(value)}</option>`).join("");
  select.value = current;
}

function filterRows(rows) {
  const confidence = document.getElementById("confidenceFilter").value;
  const signal = document.getElementById("signalFilter").value;
  const review = document.getElementById("reviewFilter").value;
  return rows.filter((row) => {
    if (confidence && row.confidence_level !== confidence) return false;
    if (signal && row.selected_signal !== signal) return false;
    if (review && String(row.analyst_review_required).toLowerCase() !== review) return false;
    return true;
  }).slice(0, 10);
}

function renderDistribution(id, payload) {
  const target = document.getElementById(id);
  const entries = Object.entries(payload || {});
  if (!entries.length) {
    target.innerHTML = unavailable("distribution");
    return;
  }
  target.innerHTML = entries.map(([key, value]) => `<span class="chip">${escapeHtml(key)}: ${value}</span>`).join("");
}

function renderTable(id, rows, columns) {
  const target = document.getElementById(id);
  if (!Array.isArray(rows) || !rows.length) {
    target.innerHTML = `<tbody><tr><td>${unavailable("table data")}</td></tr></tbody>`;
    return;
  }
  target.innerHTML = `
    <thead><tr>${columns.map((column) => `<th>${escapeHtml(column)}</th>`).join("")}</tr></thead>
    <tbody>${rows.map((row) => `<tr>${columns.map((column) => `<td>${escapeHtml(formatValue(row[column]))}</td>`).join("")}</tr>`).join("")}</tbody>
  `;
}

function metricCard([label, value]) {
  return `<div class="metric-card"><span>${escapeHtml(label)}</span><strong>${escapeHtml(formatValue(value))}</strong></div>`;
}

function unavailable(label) {
  return `<span class="chip">data unavailable: ${escapeHtml(label)}</span>`;
}

function formatValue(value) {
  if (typeof value === "number") return fmt(value);
  if (Array.isArray(value)) return value.join(", ");
  return value ?? "n/a";
}

function fmt(value) {
  return typeof value === "number" ? value.toFixed(4) : value ?? "n/a";
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
