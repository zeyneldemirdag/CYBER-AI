const DATA_BASE = "demo_data";

const pageViews = {
  home: ["hero", "pipeline", "architecture"],
  telemetry: ["cloudflare"],
  anomaly: ["anomaly"],
  chains: ["chains"],
  "ad-quality": ["ad-quality"],
  live: ["live"],
  alerts: ["alerts", "mitre"],
  research: ["graphs", "dashboard", "docs"],
  scope: ["scope"],
};

const hashViews = {
  hero: "home",
  pipeline: "home",
  architecture: "home",
  cloudflare: "telemetry",
  anomaly: "anomaly",
  chains: "chains",
  "ad-quality": "ad-quality",
  live: "live",
  alerts: "alerts",
  mitre: "alerts",
  graphs: "research",
  dashboard: "research",
  docs: "research",
  scope: "scope",
};

function applyPageView() {
  const requested = new URLSearchParams(window.location.search).get("view");
  const hashTarget = window.location.hash.slice(1);
  const view = pageViews[requested] ? requested : hashViews[hashTarget] || "home";
  const visibleSections = new Set(pageViews[view]);
  document.querySelectorAll("main > section").forEach((section) => {
    section.hidden = !visibleSections.has(section.id);
  });
  document.querySelectorAll("[data-view-link]").forEach((link) => {
    const active = link.dataset.viewLink === view;
    link.classList.toggle("active", active);
    if (active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  const titles = {
    home: "Cyber TGNN AI | Research Overview",
    telemetry: "Cyber TGNN AI | Cloudflare Telemetry",
    anomaly: "Cyber TGNN AI | Anomaly Intelligence",
    chains: "Cyber TGNN AI | Temporal Event Chains",
    "ad-quality": "Cyber TGNN AI | Advertising Traffic Quality",
    live: "Cyber TGNN AI | Live Graph-Temporal Pipeline",
    alerts: "Cyber TGNN AI | SOC Alerts",
    research: "Cyber TGNN AI | Research Outputs",
    scope: "Cyber TGNN AI | Safety and Scope",
  };
  document.title = titles[view];
  document.body.dataset.view = view;
  return view;
}

const pipelineSteps = [
  "Log CSV",
  "Preprocessing",
  "Dataset Adapter",
  "Graph Construction",
  "Temporal Graph",
  "Event Chain Correlation",
  "Ad Traffic Quality",
  "Live Streaming Foundation",
  "Entity Expansion",
  "ML Baselines",
  "GNN-ready Export",
  "Static Graph Prototype",
  "SOC Alerts",
  "MITRE Mapping",
  "Recommendations",
  "Dashboard",
];

const architectureLayers = [
  ["Data ingestion and adapters", "Sample and CICIDS-style inputs are converted into the standard event schema."],
  ["Preprocessing", "Timestamps, missing values, duplicate rows, and event fields are normalized."],
  ["Graph construction", "Event-centered nodes and edges are generated for cybersecurity log records."],
  ["Temporal graph", "Edges are assigned deterministic five-minute windows."],
  ["Temporal event chains", "Shared entities, bounded time, and behavior transitions create cautious event-to-event evidence."],
  ["Advertising traffic quality", "Post-click campaign, session, device, challenge, and conversion context produces explainable shadow-mode review signals."],
  ["Feature engineering", "Tabular, structural graph, and temporal sequence features are prepared."],
  ["Baseline ML", "Classical models provide MVP binary attack-detection baselines."],
  ["GNN-ready export", "Node mappings, edge indices, features, labels, and metadata are exported."],
  ["Static graph prototype", "Event-level static graph features are compared with graph-enriched baselines."],
  ["SOC output layer", "Model reports become standardized risk-scored SOC-style alerts."],
  ["MITRE/recommendation layer", "Alerts receive possible ATT&CK mappings and defensive guidance."],
  ["Dashboard/demo layer", "Read-only reports are exported for the Streamlit dashboard and this web demo."],
];

const cloudflareFallbackSummary = {
  total_events: 49,
  total_temporal_edges: 196,
  unique_src_ips: 26,
  unique_paths: 44,
  average_risk_score: 50.478,
  risk_level_distribution: { medium: 35, high: 14 },
  attack_type_distribution: {
    wordpress_scan: 22,
    web_scan: 16,
    sensitive_file_probe: 7,
    cloudflare_firewall_event: 4,
  },
};

const anomalyFallbackSummaries = {
  cloudflare: { source_name: "cloudflare", total_events: 49, average_anomaly_score: 38.112, high_or_critical_count: 9 },
  sample: { source_name: "sample", total_events: 34, average_anomaly_score: 34.029, high_or_critical_count: 3 },
  cicids: { source_name: "cicids", total_events: 22, average_anomaly_score: 48.682, high_or_critical_count: 0 },
};

const anomalyComponents = [
  ["Entity frequency anomaly", "Repeated entities appearing unusually often in the selected telemetry."],
  ["Path rarity", "Rare, sensitive, or suspicious-looking paths that may deserve review."],
  ["Temporal burst", "Events clustering inside short graph-temporal windows."],
  ["Graph novelty", "Uncommon relationship patterns or edge-heavy events."],
  ["Sequence anomaly", "Repeated or multi-path behavior from the same source over time."],
  ["TGNN-style memory intensity", "Elevated temporal memory signals from the TGNN-style MVP layer."],
];

const temporalChainFallback = {
  scenario_count: 10,
  total_events: 49042,
  total_temporal_event_links: 52592,
  total_linked_events: 23646,
  total_candidate_chains: 577,
  max_window_minutes: 30,
  event_level_ground_truth_available: false,
  scenarios: [],
};

const adTrafficFallback = {
  total_events: 46,
  observed_conversions: 6,
  high_or_critical_events: 10,
  temporal_click_links: 126,
  candidate_click_chains: 3,
  largest_candidate_chain: 12,
  risk_distribution: { low: 34, medium: 2, high: 5, critical: 5 },
  recommended_action_distribution: {
    routine_monitoring: 34,
    monitor_and_validate_conversion: 2,
    challenge_recommended: 5,
    analyst_review_and_temporary_restriction_candidate: 5,
  },
};

const livePipelineFallback = {
  events: 18,
  nodes: 46,
  graph_edges: 99,
  temporal_links: 30,
  entity_memories: 28,
  triage_levels: { contextual: 3, elevated_context: 3, high_context: 12 },
  read_only_api: true,
  automatic_response: false,
};

async function loadJson(name, fallback) {
  try {
    const response = await fetch(`${DATA_BASE}/${name}`);
    if (!response.ok) {
      return fallback;
    }
    return await response.json();
  } catch {
    return fallback;
  }
}

function text(value, fallback = "n/a") {
  if (value === undefined || value === null || value === "") {
    return fallback;
  }
  return String(value);
}

function numberText(value, digits = 3) {
  const numeric = Number(value);
  if (!Number.isFinite(numeric)) {
    return text(value);
  }
  return Number.isInteger(numeric) ? String(numeric) : numeric.toFixed(digits);
}

function attr(value) {
  return text(value).replaceAll("&", "&amp;").replaceAll('"', "&quot;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}

function rowsOnly(payload) {
  return Array.isArray(payload) ? payload.filter((row) => row && row.available !== false) : [];
}

function renderSummary(summary) {
  const cards = [
    ["Tests", `${summary.tests_passed ?? 79} passed`],
    ["Completed sprints", summary.completed_sprints ?? 12],
    ["Dashboard sources", summary.dashboard_sources ?? 4],
    ["Total alerts", summary.total_alerts ?? 36],
    ["High risk alerts", summary.high_risk_alerts ?? 12],
    ["Validation", `${summary.validation_command ?? "python -m pytest"} -> ${summary.validation_result ?? "79 passed"}`],
  ];
  document.querySelector("#summaryCards").innerHTML = cards
    .map(([label, value]) => `<article class="metric-card"><strong>${value}</strong><span>${label}</span></article>`)
    .join("");
}

function renderDistribution(targetSelector, distribution) {
  const entries = Object.entries(distribution || {});
  document.querySelector(targetSelector).innerHTML =
    entries
      .map(([name, count]) => `<div class="mini-row"><span>${text(name)}</span><strong>${text(count, "0")}</strong></div>`)
      .join("") || `<div class="empty-state">No distribution data exported.</div>`;
}

function renderCloudflareMetrics(summary) {
  const riskCounts = summary.risk_level_distribution || {};
  const cards = [
    ["Cleaned blocked events", summary.total_events ?? cloudflareFallbackSummary.total_events],
    ["Temporal graph edges", summary.total_temporal_edges ?? cloudflareFallbackSummary.total_temporal_edges],
    ["Unique source IPs", summary.unique_src_ips ?? cloudflareFallbackSummary.unique_src_ips],
    ["Unique requested paths", summary.unique_paths ?? cloudflareFallbackSummary.unique_paths],
    ["Average risk score", numberText(summary.average_risk_score ?? cloudflareFallbackSummary.average_risk_score)],
    ["Medium-risk events", riskCounts.medium ?? cloudflareFallbackSummary.risk_level_distribution.medium],
    ["High-risk events", riskCounts.high ?? cloudflareFallbackSummary.risk_level_distribution.high],
  ];
  document.querySelector("#cloudflareMetricCards").innerHTML = cards
    .map(([label, value]) => `<article class="metric-card cloudflare-metric"><strong>${value}</strong><span>${label}</span></article>`)
    .join("");
}

function renderCloudflareSources(rows) {
  document.querySelector("#cloudflareSourceRows").innerHTML =
    rows
      .slice(0, 10)
      .map(
        (row) => `<tr>
          <td>${text(row.src_ip)}</td>
          <td>${text(row.event_count)}</td>
          <td>${numberText(row.average_risk_score)}</td>
          <td>${numberText(row.max_risk_score)}</td>
          <td>${text(row.attack_types)}</td>
        </tr>`
      )
      .join("") || `<tr><td colspan="5">No Cloudflare source rows exported yet.</td></tr>`;
}

function renderCloudflarePaths(rows) {
  document.querySelector("#cloudflarePathRows").innerHTML =
    rows
      .slice(0, 10)
      .map(
        (row) => `<tr>
          <td>${text(row.request_path)}</td>
          <td>${text(row.event_count)}</td>
          <td>${numberText(row.average_risk_score)}</td>
          <td>${numberText(row.max_risk_score)}</td>
          <td>${text(row.attack_types)}</td>
        </tr>`
      )
      .join("") || `<tr><td colspan="5">No Cloudflare path rows exported yet.</td></tr>`;
}

function renderCloudflareBursts(rows) {
  document.querySelector("#cloudflareBurstRows").innerHTML =
    rows
      .slice(0, 10)
      .map(
        (row) => `<tr>
          <td>${text(row.time_window)}</td>
          <td>${text(row.event_count)}</td>
          <td>${text(row.unique_src_ips)}</td>
          <td>${text(row.dominant_attack_type)}</td>
          <td>${numberText(row.max_risk_score)}</td>
        </tr>`
      )
      .join("") || `<tr><td colspan="5">No temporal burst rows exported yet.</td></tr>`;
}

function renderCloudflareTriage(rows) {
  document.querySelector("#cloudflareTriageRows").innerHTML =
    rows
      .slice(0, 10)
      .map((row) => {
        const level = text(row.risk_level, "medium");
        return `<tr>
          <td>${text(row.timestamp)}</td>
          <td>${text(row.src_ip)}</td>
          <td>${text(row.request_path)}</td>
          <td>${text(row.attack_type)}</td>
          <td>${numberText(row.risk_score)}</td>
          <td><span class="risk ${riskClass(level)}">${level}</span></td>
          <td>${text(row.explanation, "No explanation exported for this triage row.")}</td>
        </tr>`;
      })
      .join("") || `<tr><td colspan="7">No Cloudflare triage rows exported yet.</td></tr>`;
}

function renderCloudflareSection(summary, sources, paths, bursts, triageRows) {
  const normalizedSummary = summary && summary.total_events ? summary : cloudflareFallbackSummary;
  renderCloudflareMetrics(normalizedSummary);
  renderDistribution("#cloudflareRiskDistribution", normalizedSummary.risk_level_distribution);
  renderDistribution("#cloudflareAttackTypes", normalizedSummary.attack_type_distribution);
  renderCloudflareSources(rowsOnly(sources));
  renderCloudflarePaths(rowsOnly(paths));
  renderCloudflareBursts(rowsOnly(bursts));
  renderCloudflareTriage(rowsOnly(triageRows));
}

function renderPipeline() {
  document.querySelector("#pipelineTrack").innerHTML = pipelineSteps
    .map(
      (step, index) =>
        `<article class="pipeline-step"><span class="number">${index + 1}</span><strong>${step}</strong></article>`
    )
    .join("");
}

function renderArchitecture() {
  document.querySelector("#architectureGrid").innerHTML = architectureLayers
    .map(
      ([title, description], index) =>
        `<article class="architecture-card"><span>Layer ${index + 1}</span><h3>${title}</h3><p>${description}</p></article>`
    )
    .join("");
}

function riskClass(level) {
  const normalized = text(level, "low").toLowerCase();
  if (["critical", "high", "medium", "low"].includes(normalized)) {
    return normalized;
  }
  return "low";
}

function anomalyClass(level) {
  return riskClass(level);
}

function renderAlerts(alerts) {
  const rows = alerts.slice(0, 8).map((alert) => {
    const level = text(alert.risk_level, "low");
    const technique = text(alert.mitre_technique_id, "unknown");
    const techniqueName = text(alert.mitre_technique_name, "Needs Triage");
    return `<tr>
      <td>${text(alert.source_name)}</td>
      <td><span class="risk ${riskClass(level)}">${level}</span></td>
      <td>${text(alert.risk_score)}</td>
      <td>${technique}<br><span class="muted">${techniqueName}</span></td>
      <td>${text(alert.explanation, "No explanation exported for this alert.")}</td>
    </tr>`;
  });
  document.querySelector("#alertRows").innerHTML =
    rows.join("") || `<tr><td colspan="5">No alert data exported yet. Run python src/run_web_demo_export.py.</td></tr>`;
}

function renderAnomalySourceCards(summaries) {
  const labels = {
    cloudflare: "Cloudflare",
    sample: "Sample",
    cicids: "CICIDS-style",
  };
  document.querySelector("#anomalySourceCards").innerHTML = Object.entries(summaries)
    .map(([key, summary]) => {
      const total = summary.total_events ?? anomalyFallbackSummaries[key].total_events;
      const average = numberText(summary.average_anomaly_score ?? anomalyFallbackSummaries[key].average_anomaly_score);
      const highCritical = summary.high_or_critical_count ?? anomalyFallbackSummaries[key].high_or_critical_count;
      return `<article class="metric-card anomaly-source-card">
        <span>${labels[key]}</span>
        <strong>${total}</strong>
        <small>Total events</small>
        <div class="anomaly-card-meta">
          <span>avg ${average}</span>
          <span>high/critical ${highCritical}</span>
        </div>
      </article>`;
    })
    .join("");
}

function renderAnomalyComponents() {
  document.querySelector("#anomalyComponentCards").innerHTML = anomalyComponents
    .map(
      ([title, description]) => `<article class="architecture-card anomaly-component-card">
        <span>Signal</span>
        <h3>${title}</h3>
        <p>${description}</p>
      </article>`
    )
    .join("");
}

function renderAnomalyLevels(summary) {
  renderDistribution("#anomalyCloudflareLevels", summary.anomaly_level_distribution || {});
}

function renderAnomalyEntities(rows) {
  document.querySelector("#anomalyEntityRows").innerHTML =
    rows
      .slice(0, 10)
      .map(
        (row) => `<tr>
          <td>${text(row.src_ip ?? row.entity ?? row.value ?? row.user ?? row.host)}</td>
          <td>${text(row.event_count)}</td>
          <td>${numberText(row.average_anomaly_score)}</td>
          <td>${numberText(row.max_anomaly_score)}</td>
        </tr>`
      )
      .join("") || `<tr><td colspan="4">No anomalous entity rows exported yet.</td></tr>`;
}

function renderAnomalyPaths(rows) {
  document.querySelector("#anomalyPathRows").innerHTML =
    rows
      .slice(0, 10)
      .map(
        (row) => `<tr>
          <td>${text(row.request_path)}</td>
          <td>${text(row.event_count)}</td>
          <td>${numberText(row.average_anomaly_score)}</td>
          <td>${numberText(row.max_anomaly_score)}</td>
        </tr>`
      )
      .join("") || `<tr><td colspan="4">No anomalous path rows exported for this source.</td></tr>`;
}

function renderAnomalyTemporalWindows(rows) {
  document.querySelector("#anomalyTemporalRows").innerHTML =
    rows
      .slice(0, 10)
      .map(
        (row) => `<tr>
          <td>${text(row.time_window ?? row.window_id)}</td>
          <td>${text(row.event_count)}</td>
          <td>${numberText(row.average_anomaly_score)}</td>
          <td>${numberText(row.max_anomaly_score)}</td>
        </tr>`
      )
      .join("") || `<tr><td colspan="4">No temporal anomaly windows exported yet.</td></tr>`;
}

function renderAnomalyEvents(rows) {
  document.querySelector("#anomalyEventRows").innerHTML =
    rows
      .slice(0, 10)
      .map((row) => {
        const level = text(row.anomaly_level, "medium");
        return `<tr>
          <td>${text(row.timestamp)}</td>
          <td>${text(row.src_ip)}</td>
          <td>${text(row.request_path)}</td>
          <td>${text(row.event_type)}</td>
          <td>${text(row.action)}</td>
          <td>${text(row.attack_type)}</td>
          <td>${numberText(row.anomaly_score)}</td>
          <td><span class="risk ${anomalyClass(level)}">${level}</span></td>
          <td>${text(row.anomaly_reasons)}</td>
          <td>${text(row.analyst_note)}</td>
        </tr>`;
      })
      .join("") || `<tr><td colspan="10">No anomaly event rows exported yet.</td></tr>`;
}

function renderAnomalySection(summaries, cloudflareEntities, cloudflarePaths, cloudflareTemporal, cloudflareEvents) {
  const normalized = {
    cloudflare: summaries.cloudflare?.total_events ? summaries.cloudflare : anomalyFallbackSummaries.cloudflare,
    sample: summaries.sample?.total_events ? summaries.sample : anomalyFallbackSummaries.sample,
    cicids: summaries.cicids?.total_events ? summaries.cicids : anomalyFallbackSummaries.cicids,
  };
  renderAnomalySourceCards(normalized);
  renderAnomalyComponents();
  renderAnomalyLevels(normalized.cloudflare);
  renderAnomalyEntities(rowsOnly(cloudflareEntities));
  renderAnomalyPaths(rowsOnly(cloudflarePaths));
  renderAnomalyTemporalWindows(rowsOnly(cloudflareTemporal));
  renderAnomalyEvents(rowsOnly(cloudflareEvents));
}

function scenarioLabel(value) {
  return text(value, "unknown")
    .replace(/^splunk_/, "")
    .replaceAll("_", " ")
    .replace(/\bt(\d{4})\s+(\d{3})\b/i, "T$1.$2")
    .replace(/\bt(\d{4})\b/i, "T$1");
}

function renderTemporalChainMetrics(summary) {
  const scenarios = Array.isArray(summary.scenarios) ? summary.scenarios : [];
  const meaningfulTransitions = scenarios.reduce((total, item) => total + Number(item.behavior_transition_links || 0), 0);
  const cards = [
    ["Verified scenarios", summary.scenario_count ?? 10],
    ["Real lab events", summary.total_events ?? 49042],
    ["Directional event links", summary.total_temporal_event_links ?? 52592],
    ["Linked events", summary.total_linked_events ?? 23646],
    ["Candidate chains", summary.total_candidate_chains ?? 577],
    ["Multi-step transitions", meaningfulTransitions || 13111],
  ];
  document.querySelector("#chainMetricCards").innerHTML = cards
    .map(([label, value]) => `<article class="metric-card threat-metric"><strong>${value}</strong><span>${label}</span></article>`)
    .join("");
}

function renderTemporalChainScenarios(summary) {
  const scenarios = Array.isArray(summary.scenarios) ? summary.scenarios : [];
  document.querySelector("#chainScenarioRows").innerHTML =
    scenarios
      .map(
        (row) => `<tr>
          <td>${scenarioLabel(row.scenario_id)}</td>
          <td>${text(row.total_events)}</td>
          <td>${text(row.temporal_event_links)}</td>
          <td>${numberText(Number(row.linked_event_ratio || 0) * 100, 1)}%</td>
          <td>${text(row.behavior_transition_links, "0")}</td>
          <td>${text(row.candidate_chain_count)}</td>
          <td>${text(row.largest_candidate_chain_events)}</td>
        </tr>`
      )
      .join("") || `<tr><td colspan="7">No temporal chain scenario data exported yet.</td></tr>`;
}

function renderTemporalChainLinks(rows) {
  document.querySelector("#chainLinkRows").innerHTML =
    rows
      .slice(0, 6)
      .map(
        (row) => `<div class="chain-link-item">
          <div class="chain-link-head">
            <code>${text(row.source_event_id)}</code>
            <span class="chain-arrow">→</span>
            <code>${text(row.target_event_id)}</code>
            <strong>${numberText(row.link_score, 1)}</strong>
          </div>
          <p>${text(row.behavior_transition).replaceAll("_", " ")}</p>
          <small>${text(row.shared_entity_types)} · ${text(row.time_delta_seconds)} seconds · ${scenarioLabel(row.scenario_id)}</small>
        </div>`
      )
      .join("") || `<div class="empty-state">No explicit temporal links exported yet.</div>`;
}

function renderTemporalChainCards(rows) {
  document.querySelector("#chainCards").innerHTML =
    rows
      .slice(0, 6)
      .map(
        (row) => `<article class="candidate-chain-card">
          <div><code>${text(row.chain_id)}</code><strong>${numberText(row.candidate_chain_score, 1)}</strong></div>
          <h4>${text(row.event_count)} events · ${text(row.duration_seconds)} seconds</h4>
          <p>${text(row.behavior_transitions, "Repeated entity-continuous behavior").replaceAll("|", " · ").replaceAll("_", " ")}</p>
          <small>${scenarioLabel(row.scenario_id)} · ${text(row.shared_entity_types)}</small>
        </article>`
      )
      .join("") || `<div class="empty-state">No candidate chain summaries exported yet.</div>`;
}

function renderTemporalChainSection(summary, topLinks, topChains) {
  const normalized = summary?.total_temporal_event_links ? summary : temporalChainFallback;
  renderTemporalChainMetrics(normalized);
  renderTemporalChainScenarios(normalized);
  renderTemporalChainLinks(rowsOnly(topLinks));
  renderTemporalChainCards(rowsOnly(topChains));
}

function renderAdTrafficQuality(summary, readiness, events, chains) {
  const normalized = summary?.total_events ? summary : adTrafficFallback;
  const cards = [
    ["Lab click events", normalized.total_events],
    ["Observed conversions", normalized.observed_conversions],
    ["High / critical review", normalized.high_or_critical_events],
    ["Temporal click links", normalized.temporal_click_links],
    ["Candidate sequences", normalized.candidate_click_chains],
    ["Largest sequence", normalized.largest_candidate_chain],
  ];
  document.querySelector("#adQualityMetricCards").innerHTML = cards
    .map(([label, value]) => `<article class="metric-card"><strong>${text(value, "0")}</strong><span>${label}</span></article>`)
    .join("");

  renderDistribution("#adQualityRiskRows", normalized.risk_distribution);
  renderDistribution("#adQualityActionRows", normalized.recommended_action_distribution);
  const ready = readiness?.ready_for_ad_attribution === true;
  document.querySelector("#adQualityReadinessStatus").textContent = ready
    ? "Advertising context available"
    : "Advertising context incomplete";
  const missing = Array.isArray(readiness?.missing_fields) ? readiness.missing_fields.join(", ") : "click/session/conversion context";
  document.querySelector("#adQualityReadinessNote").textContent = ready
    ? "The exported schema contains the minimum attribution context for a shadow-mode pilot."
    : `Current firewall export is missing: ${missing}. Firewall events alone cannot determine billing validity.`;

  document.querySelector("#adQualityEventRows").innerHTML = rowsOnly(events)
    .slice(0, 12)
    .map((row) => {
      const level = text(row.traffic_quality_level, "low").toLowerCase();
      return `<tr>
        <td><code>${text(row.event_id)}</code></td>
        <td>${text(row.campaign_id)}</td>
        <td>${numberText(row.traffic_quality_score, 1)}</td>
        <td><span class="risk ${level}">${level}</span></td>
        <td>${text(row.reason_features).replaceAll("|", " · ").replaceAll("_", " ")}</td>
        <td>${text(row.recommended_action).replaceAll("_", " ")}</td>
      </tr>`;
    })
    .join("") || `<tr><td colspan="6">No advertising traffic-quality events exported yet.</td></tr>`;

  document.querySelector("#adQualityChainRows").innerHTML = rowsOnly(chains)
    .slice(0, 10)
    .map(
      (row) => `<tr>
        <td><code>${text(row.chain_id)}</code></td>
        <td>${text(row.event_count)}</td>
        <td>${text(row.link_count)}</td>
        <td>${numberText(row.duration_seconds, 1)}s</td>
        <td>${text(row.shared_entity_types).replaceAll("|", " · ")}</td>
        <td>${numberText(row.max_traffic_quality_score, 1)}</td>
      </tr>`
    )
    .join("") || `<tr><td colspan="6">No candidate click sequences exported yet.</td></tr>`;
}

function renderLivePipeline(summary, events, links, apiConnected = false) {
  const normalized = summary?.events !== undefined ? summary : livePipelineFallback;
  const cards = [
    ["Processed events", normalized.events],
    ["Graph nodes", normalized.nodes],
    ["Graph edges", normalized.graph_edges],
    ["Temporal links", normalized.temporal_links],
    ["Entity memories", normalized.entity_memories],
    ["Automatic response", normalized.automatic_response ? "enabled" : "disabled"],
  ];
  document.querySelector("#liveMetricCards").innerHTML = cards
    .map(([label, value]) => `<article class="metric-card"><strong>${text(value, "0")}</strong><span>${label}</span></article>`)
    .join("");

  const collectors = Array.isArray(normalized.collectors) ? normalized.collectors : [];
  const sourceTotals = normalized.event_sources || {};
  document.querySelector("#liveCollectorRows").innerHTML = collectors
    .map((collector) => {
      const statusClass = collector.status === "collected" || collector.status === "waiting_for_new_files" || collector.status === "waiting_for_new_events" ? "healthy" : "warning";
      return `<article class="collector-health-card ${statusClass}">
        <span>${text(collector.collector_name).replaceAll("_", " ")}</span>
        <strong>${text(collector.status).replaceAll("_", " ")}</strong>
        <small>${text(sourceTotals[collector.collector_name] ?? collector.events_enqueued, "0")} events stored from this source</small>
      </article>`;
    })
    .join("") || `<div class="empty-state">No source collector health has been exported yet.</div>`;

  const status = document.querySelector("#liveApiStatus");
  const dot = document.querySelector("#liveApiDot");
  status.textContent = apiConnected ? "Local API connected" : "Static snapshot";
  dot.classList.toggle("connected", apiConnected);

  document.querySelector("#liveEventRows").innerHTML = rowsOnly(events)
    .slice(0, 10)
    .map(
      (row) => `<tr>
        <td>${text(row.timestamp)}</td>
        <td>${text(row.event_type)}</td>
        <td>${text(row.temporal_link_count, "0")}</td>
        <td>${numberText(row.max_memory_intensity, 2)}</td>
        <td>${text(row.triage_level, "contextual").replaceAll("_", " ")}</td>
        <td><button class="inline-review-button" type="button" data-review-event="${attr(row.event_id)}">Review</button></td>
      </tr>`
    )
    .join("") || `<tr><td colspan="6">No processed live events available.</td></tr>`;
  bindReviewButtons();

  document.querySelector("#liveLinkRows").innerHTML = rowsOnly(links)
    .slice(0, 8)
    .map(
      (row) => `<div class="chain-link-item live-link-item">
        <div class="chain-link-head"><code>${text(row.source_event_id)}</code><span class="chain-arrow">→</span><code>${text(row.target_event_id)}</code><strong>${numberText(row.link_score, 1)}</strong></div>
        <p>${text(row.shared_entity_types).replaceAll("|", " · ")}</p>
        <small>${numberText(row.time_delta_seconds, 1)} seconds · candidate continuity only</small>
      </div>`
    )
    .join("") || `<div class="empty-state">No live temporal links available.</div>`;
}

function renderReviewContext(review) {
  const event = review.event || {};
  const evidence = review.evidence || {};
  const links = Array.isArray(evidence.temporal_links) ? evidence.temporal_links : [];
  const content = document.querySelector("#feedbackReviewContent");
  content.innerHTML = `
    <div class="review-event-grid">
      <div><span>Event</span><strong><code>${text(event.event_id)}</code></strong></div>
      <div><span>Environment</span><strong>${text(event.environment_id).replaceAll("_", " ")}</strong></div>
      <div><span>Triage</span><strong>${text(event.triage_level, "contextual").replaceAll("_", " ")}</strong></div>
      <div><span>Temporal score</span><strong>${numberText(event.temporal_intensity_score, 1)}</strong></div>
    </div>
    <p class="review-explanation">${text(event.explanation, "No explanation exported for this event.")}</p>
    <div class="review-link-list">
      ${
        links
          .slice(0, 5)
          .map(
            (link) => `<div class="review-link">
              <strong>${numberText(link.link_score, 1)} link score</strong>
              <span>${text(link.shared_entity_types).replaceAll("|", " Â· ")} | ${numberText(link.time_delta_seconds, 1)} seconds</span>
            </div>`
          )
          .join("") || `<div class="empty-state">No temporal links are attached to this event.</div>`
      }
    </div>
    <p class="caution-note">${text(review.caution_note)}</p>
  `;
  document.querySelector("#feedbackEventId").value = text(event.event_id);
  document.querySelector("#feedbackForm").hidden = false;
  document.querySelector("#feedbackSaveStatus").textContent = "";
}

async function openReview(eventId) {
  const content = document.querySelector("#feedbackReviewContent");
  content.innerHTML = `<div class="empty-state">Loading local evidence package...</div>`;
  try {
    const response = await fetch(`http://127.0.0.1:8765/review?event_id=${encodeURIComponent(eventId)}`, { cache: "no-store" });
    if (!response.ok) throw new Error("review unavailable");
    renderReviewContext(await response.json());
  } catch {
    document.querySelector("#feedbackForm").hidden = true;
    content.innerHTML = `<div class="empty-state">Live API is not available. Start the local collector/API service to inspect evidence and save analyst feedback.</div>`;
  }
}

function bindReviewButtons() {
  document.querySelectorAll("[data-review-event]").forEach((button) => {
    button.addEventListener("click", () => openReview(button.dataset.reviewEvent));
  });
}

function initFeedbackForm() {
  const form = document.querySelector("#feedbackForm");
  if (!form) return;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const status = document.querySelector("#feedbackSaveStatus");
    status.textContent = "Saving local feedback...";
    const payload = {
      event_id: document.querySelector("#feedbackEventId").value,
      analyst_verdict: document.querySelector("#feedbackVerdict").value,
      confidence: document.querySelector("#feedbackConfidence").value,
      notes: document.querySelector("#feedbackNotes").value,
    };
    try {
      const response = await fetch("http://127.0.0.1:8765/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error("feedback save failed");
      const result = await response.json();
      status.textContent = `Saved locally. Total feedback records: ${text(result.summary?.feedback_count, "1")}.`;
      document.querySelector("#feedbackNotes").value = "";
    } catch {
      status.textContent = "Could not save feedback. Confirm the local API is running on 127.0.0.1:8765.";
    }
  });
}

function renderEnvironmentIsolation(isolation) {
  const valid = isolation?.valid === true;
  const status = document.querySelector("#environmentIsolationStatus");
  status.textContent = valid
    ? `Validated: ${text(isolation.environment_count, "0")} environments, ${text(isolation.cross_environment_links, "0")} cross-environment links.`
    : "Environment isolation audit is unavailable or requires review.";
  status.classList.toggle("isolation-valid", valid);
  const linkCounts = Object.fromEntries(
    (Array.isArray(isolation?.temporal_links_by_environment) ? isolation.temporal_links_by_environment : []).map((row) => [row.environment_id, row.link_count])
  );
  const environments = Array.isArray(isolation?.environments) ? isolation.environments : [];
  document.querySelector("#liveEnvironmentRows").innerHTML = environments
    .map(
      (environment) => `<article class="collector-health-card healthy environment-card">
        <span>${text(environment.environment_id).replaceAll("_", " ")}</span>
        <strong>${text(environment.event_count, "0")} events</strong>
        <small>${text(linkCounts[environment.environment_id], "0")} isolated temporal links · ${text(environment.source_count, "0")} source</small>
      </article>`
    )
    .join("") || `<div class="empty-state">No environment inventory exported yet.</div>`;
}

function renderFeedbackReadiness(readiness) {
  const normalized = readiness || {};
  const cards = [
    ["Reviewed events", normalized.feedback_count ?? 0],
    ["Minimum target", normalized.minimum_recommended_feedback_count ?? 20],
    ["False-positive rate", numberText((normalized.false_positive_rate ?? 0) * 100, 1) + "%"],
    ["Useful signal rate", numberText((normalized.useful_signal_rate ?? 0) * 100, 1) + "%"],
    ["Needs evidence", numberText((normalized.needs_more_evidence_rate ?? 0) * 100, 1) + "%"],
    ["Auto tuning", normalized.tuning_allowed_automatically ? "enabled" : "disabled"],
  ];
  const metrics = document.querySelector("#feedbackReadinessMetrics");
  if (metrics) {
    metrics.innerHTML = cards
      .map(([label, value]) => `<article class="metric-card"><strong>${text(value, "0")}</strong><span>${label}</span></article>`)
      .join("");
  }

  const decision = document.querySelector("#feedbackReadinessDecision");
  if (!decision) return;
  const status = text(normalized.readiness_status, "needs_feedback").replaceAll("_", " ");
  decision.innerHTML = `
    <div class="readiness-status-pill">${status}</div>
    <h4>${text(normalized.decision, "Collect analyst feedback before changing thresholds.")}</h4>
    <p>${text(normalized.rationale, "No readiness rationale has been exported yet.")}</p>
    <small>${text(normalized.caution_note, "Feedback readiness is analyst decision support only.")}</small>
  `;
}

async function connectLiveApi(staticSummary, staticEvents, staticLinks) {
  try {
    const [summaryResponse, eventsResponse, linksResponse] = await Promise.all([
      fetch("http://127.0.0.1:8765/summary", { cache: "no-store" }),
      fetch("http://127.0.0.1:8765/events?limit=20", { cache: "no-store" }),
      fetch("http://127.0.0.1:8765/links?limit=20", { cache: "no-store" }),
    ]);
    if (!summaryResponse.ok || !eventsResponse.ok || !linksResponse.ok) throw new Error("live API unavailable");
    renderLivePipeline(await summaryResponse.json(), await eventsResponse.json(), await linksResponse.json(), true);
  } catch {
    renderLivePipeline(staticSummary, staticEvents, staticLinks, false);
  }
}

function renderRiskBreakdown(dashboardSummary) {
  const counts = dashboardSummary.risk_level_counts_global || {};
  const ordered = ["critical", "high", "medium", "low"];
  document.querySelector("#riskBreakdown").innerHTML = ordered
    .map((level) => `<div class="mini-row"><span>${level}</span><strong>${counts[level] ?? 0}</strong></div>`)
    .join("");
}

function renderMitre(summaryRows) {
  document.querySelector("#mitreCounts").innerHTML =
    summaryRows
      .map((row) => `<div class="mini-row"><span>${text(row.technique_id)}</span><strong>${text(row.count, "0")}</strong></div>`)
      .join("") || `<div class="mini-row"><span>No exported MITRE summary</span><strong>0</strong></div>`;
}

function renderRecommendations(recommendations) {
  document.querySelector("#recommendationCards").innerHTML = recommendations
    .map(
      (item) => `<article class="recommendation-card">
        <strong>${text(item.technique_id)} | ${text(item.name)}</strong>
        <p>${text(item.recommendation)}</p>
      </article>`
    )
    .join("");
}

function renderGraphs(graphImages) {
  const available = graphImages.available || [];
  const missing = graphImages.missing || [];
  const cards = available.map(
    (image) => `<article class="graph-card">
      <h3>${text(image.title)}</h3>
      <img src="${image.path}" alt="${text(image.title)} visualization" />
    </article>`
  );
  const placeholders = missing.map(
    (image) => `<article class="graph-card">
      <h3>${text(image.name)}</h3>
      <div class="placeholder">Graph image unavailable: ${text(image.reason)}</div>
    </article>`
  );
  document.querySelector("#graphCards").innerHTML =
    [...cards, ...placeholders].join("") || `<article class="graph-card"><div class="placeholder">No graph image metadata exported.</div></article>`;
}

async function init() {
  renderPipeline();
  renderArchitecture();

  const [summary, dashboardSummary, alerts, mitreSummary, recommendations, graphImages] = await Promise.all([
    loadJson("project_summary.json", {}),
    loadJson("dashboard_summary.json", {}),
    loadJson("top_alerts.json", []),
    loadJson("mitre_technique_summary.json", []),
    loadJson("recommendations.json", []),
    loadJson("graph_images.json", { available: [], missing: [] }),
  ]);
  const [cloudflareSummary, cloudflareSources, cloudflarePaths, cloudflareBursts, cloudflareTriage] = await Promise.all([
    loadJson("cloudflare_tgnn_summary.json", cloudflareFallbackSummary),
    loadJson("cloudflare_top_risky_sources.json", []),
    loadJson("cloudflare_top_risky_paths.json", []),
    loadJson("cloudflare_temporal_bursts.json", []),
    loadJson("cloudflare_tgnn_triage_output.json", []),
  ]);
  const [
    anomalyCloudflareSummary,
    anomalySampleSummary,
    anomalyCicidsSummary,
    anomalyCloudflareEvents,
    anomalyCloudflareEntities,
    anomalyCloudflarePaths,
    anomalyCloudflareTemporal,
  ] = await Promise.all([
    loadJson("anomaly_cloudflare_summary.json", anomalyFallbackSummaries.cloudflare),
    loadJson("anomaly_sample_summary.json", anomalyFallbackSummaries.sample),
    loadJson("anomaly_cicids_summary.json", anomalyFallbackSummaries.cicids),
    loadJson("anomaly_cloudflare_events.json", []),
    loadJson("anomaly_cloudflare_top_entities.json", []),
    loadJson("anomaly_cloudflare_top_paths.json", []),
    loadJson("anomaly_cloudflare_temporal_windows.json", []),
  ]);
  const [temporalChainSummary, temporalTopLinks, temporalTopChains] = await Promise.all([
    loadJson("splunk_temporal_chain_summary.json", temporalChainFallback),
    loadJson("splunk_temporal_top_links.json", []),
    loadJson("splunk_temporal_top_chains.json", []),
  ]);
  const [adTrafficSummary, adTrafficReadiness, adTrafficEvents, adTrafficChains] = await Promise.all([
    loadJson("ad_traffic_quality_summary.json", adTrafficFallback),
    loadJson("ad_traffic_cloudflare_readiness.json", {}),
    loadJson("ad_traffic_quality_events.json", []),
    loadJson("ad_traffic_candidate_chains.json", []),
  ]);
  const [livePipelineSummary, livePipelineEvents, livePipelineLinks, environmentIsolation] = await Promise.all([
    loadJson("live_pipeline_summary.json", livePipelineFallback),
    loadJson("live_pipeline_recent_events.json", []),
    loadJson("live_pipeline_recent_links.json", []),
    loadJson("environment_isolation_summary.json", {}),
  ]);
  const feedbackReadiness = await loadJson("feedback_readiness_summary.json", {});

  renderSummary(summary);
  renderCloudflareSection(cloudflareSummary, cloudflareSources, cloudflarePaths, cloudflareBursts, cloudflareTriage);
  renderAnomalySection(
    { cloudflare: anomalyCloudflareSummary, sample: anomalySampleSummary, cicids: anomalyCicidsSummary },
    anomalyCloudflareEntities,
    anomalyCloudflarePaths,
    anomalyCloudflareTemporal,
    anomalyCloudflareEvents
  );
  renderTemporalChainSection(temporalChainSummary, temporalTopLinks, temporalTopChains);
  renderAdTrafficQuality(adTrafficSummary, adTrafficReadiness, adTrafficEvents, adTrafficChains);
  renderEnvironmentIsolation(environmentIsolation);
  renderFeedbackReadiness(feedbackReadiness);
  await connectLiveApi(livePipelineSummary, livePipelineEvents, livePipelineLinks);
  renderAlerts(alerts);
  renderRiskBreakdown(dashboardSummary);
  renderMitre(mitreSummary);
  renderRecommendations(recommendations);
  renderGraphs(graphImages);

  if (window.location.hash) {
    const target = document.querySelector(window.location.hash);
    window.requestAnimationFrame(() => target?.scrollIntoView({ block: "start", behavior: "instant" }));
  }
}

applyPageView();
initFeedbackForm();
init();
