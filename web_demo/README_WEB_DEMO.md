# Cyber TGNN AI Portfolio Web Demo

This folder contains a polished static portfolio/demo website for the defensive Cyber TGNN AI MVP. It is read-only and uses existing generated project outputs from `reports/dashboard_bundle/` and `reports/`.

The visual theme uses a dark navy SOC research-lab aesthetic with controlled cyan/blue neon accents, glassmorphism cards, cautious safety notes, and read-only dashboard-inspired sections. Red neon is reserved for attack-related evidence, candidate temporal chains, and elevated SOC risk so color retains operational meaning.

## Generate Demo Data

From the project root:

```bash
python src/run_web_demo_export.py
```

This creates JSON snapshots in:

```text
web_demo/demo_data/
web_demo/demo_data/images/
```

## Run Locally

On Windows, double-click:

```text
web_demo/start_web_demo.bat
```

This starts the Python server and opens the home view. Keep the minimized server window running while using the site.

Alternatively, use a terminal:

Use a simple local static server:

```bash
cd web_demo
python -m http.server 8080
```

Then open:

```text
http://localhost:8080
```

The top navigation opens focused page views instead of stacking every section on one long page:

- `index.html` - Home and architecture overview
- `index.html?view=telemetry` - Cloudflare telemetry
- `index.html?view=anomaly` - Graph-temporal anomaly intelligence
- `index.html?view=chains` - Explicit temporal event chains
- `index.html?view=ad-quality` - Advertising traffic quality shadow-mode MVP
- `index.html?view=live` - Local live graph-temporal pipeline status
- `index.html?view=alerts` - SOC alerts and possible MITRE mappings
- `index.html?view=research` - Graphs, dashboard, and documentation
- `index.html?view=scope` - Safety boundaries and future work

Legacy anchors such as `index.html#chains` remain supported and are routed to the matching focused view.

Opening `index.html` directly may not load JSON data in some browsers because local file requests can be restricted.

XAMPP is not required. The Python static server must remain running while the browser uses `localhost:8080`.

## What The Demo Shows

- Project pipeline and architecture layers
- Test and sprint status
- SOC-style alert snapshots from existing reports
- Possible MITRE technique mappings
- Defensive recommendation previews
- Entity-expanded graph images when available
- Cloudflare TGNN-style temporal triage section
- Graph-Temporal Anomaly Intelligence section
- Explicit entity-aware temporal event-chain section backed by Splunk Attack Range reports
- Post-click advertising traffic quality section using synthetic laboratory data
- Local append-only streaming, incremental graph, and temporal-memory status
- Local analyst feedback and sanitized evidence review for live events
- Links to final documentation files
- Safety and scope boundaries

## Cloudflare TGNN-style Temporal Triage Section

The Cloudflare section visualizes real Cloudflare-blocked firewall events exported from the defensive TGNN-style temporal triage flow. It shows summary metrics, risk distribution, top risky sources, top risky paths, temporal bursts, and example triage alerts.

This section is read-only. It uses TGNN-style temporal memory triage signals, but it does not confirm attack attribution, does not claim a balanced ML benchmark, and does not execute response actions.

## Graph-Temporal Anomaly Intelligence Section

The anomaly section visualizes Sprint-16 anomaly scoring outputs from existing log, graph, temporal edge, and TGNN-style memory signals.

It is SIEM/SOAR-adjacent decision support, not a SIEM/SOAR replacement. It does not claim confirmed attack attribution, APT detection, or production-grade detection. It is read-only and intended for cautious analyst triage review.

## Explicit Temporal Event Chains

The chain section loads the generated ten-scenario Splunk Attack Data reports and displays directional `POSSIBLY_PRECEDES` links, shared entity evidence, bounded time deltas, behavior transitions, scenario coverage, and candidate chain summaries.

These outputs represent entity-aware temporal continuity for analyst review. They are not confirmed attack chains, compromise evidence, actor attribution, or event-level detection ground truth.

## Advertising Traffic Quality

The Ad Quality view presents explainable post-click traffic-quality scores, temporal click relationships, candidate sequences, and cautious routing recommendations. It uses synthetic laboratory data until privacy-reviewed click, campaign, session, device, challenge, and verified conversion telemetry is available.

It does not confirm click fraud, guarantee billing prevention, reverse charges, or automatically block visitors, IP addresses, or advertising campaigns.

## Live Graph-Temporal Pipeline

The Live view loads static Sprint-41 snapshots and attempts a local connection to `http://127.0.0.1:8765` when the local API is running. The API omits raw IP/user/entity values from its event response, keeps telemetry/model outputs read-only, and only accepts local analyst feedback annotations.

Sprint-42 collector health is displayed for the Windows system log, authorized Windows export fallback, and Cloudflare JSON drop folder. Access failures are operational warnings, not attack indicators.

Sprint-43 environment cards explicitly separate taxi-site, local-Windows, and laboratory telemetry. A valid audit requires zero cross-environment links and zero graph namespace mismatches.

Sprint-44 adds a local analyst feedback panel. Event review packages are sanitized and feedback labels are stored locally under `reports/analyst_feedback/`. This local feedback write does not change model outputs, retrain models, execute response actions, confirm attacks, or attribute actors.

This view represents a local streaming and analyst-review foundation, not production monitoring, confirmed detection, or automated response.

## Safety Scope

This demo is defensive, read-only, and intended for portfolio presentation and analyst decision support. It does not confirm attacks, execute response actions, provide offensive guidance, retrain models, or claim production SOC readiness.
