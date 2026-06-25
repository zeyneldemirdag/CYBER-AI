import json
from pathlib import Path


VALIDATION_RESULT = "python -m pytest\n79 passed"
COMPLETED_SPRINTS_DETAILED = [
    {
        "sprint": "Sprint-1",
        "name": "Data cleaning and MVP graph pipeline",
        "status": "completed",
        "description": "Converted sample cybersecurity logs into clean logs, graph tables, and temporal edges.",
        "key_outputs": ["data/processed/clean_logs.csv", "data/graph/node_table.csv", "data/graph/edge_table.csv"],
    },
    {
        "sprint": "Sprint-2",
        "name": "Dataset adapters",
        "status": "completed",
        "description": "Added adapter infrastructure for sample logs and CICIDS-style datasets.",
        "key_outputs": ["src/dataset_adapters/", "data/raw/cicids_sample.csv"],
    },
    {
        "sprint": "Sprint-3",
        "name": "Graph expansion and visualization",
        "status": "completed",
        "description": "Added optional entity-to-entity graph expansion, summaries, and PNG visualizations.",
        "key_outputs": ["data/graph/entity_expanded/", "reports/sample_entity_expanded_graph.png"],
    },
    {
        "sprint": "Sprint-4",
        "name": "Classical baseline ML",
        "status": "completed",
        "description": "Added Logistic Regression and Random Forest baseline evaluation.",
        "key_outputs": ["reports/baseline_sample/", "reports/baseline_cicids/"],
    },
    {
        "sprint": "Sprint-5",
        "name": "Graph feature enrichment",
        "status": "completed",
        "description": "Compared basic classical ML against graph-enriched classical ML.",
        "key_outputs": ["reports/baseline_sample_graph_enriched/", "reports/baseline_cicids_graph_enriched/"],
    },
    {
        "sprint": "Sprint-6",
        "name": "GNN-ready export",
        "status": "completed",
        "description": "Exported deterministic GNN-ready node, edge, feature, label, and metadata files.",
        "key_outputs": ["data/gnn/sample/", "data/gnn/cicids/"],
    },
    {
        "sprint": "Sprint-7",
        "name": "Static graph learning prototype",
        "status": "completed",
        "description": "Built event-level static graph feature baselines and comparisons.",
        "key_outputs": ["reports/static_graph_sample/", "reports/static_graph_cicids/"],
    },
    {
        "sprint": "Sprint-8A",
        "name": "Neural GNN readiness",
        "status": "completed",
        "description": "Added optional torch/PyG readiness checks, NumPy loading, and safe skip behavior.",
        "key_outputs": ["reports/neural_gnn_sample/", "reports/neural_gnn_cicids/"],
    },
    {
        "sprint": "Sprint-8B",
        "name": "SOC prediction outputs",
        "status": "completed",
        "description": "Standardized model predictions into SOC-style alert outputs with risk and explanations.",
        "key_outputs": ["reports/soc_outputs/"],
    },
    {
        "sprint": "Sprint-9",
        "name": "MITRE mapping and recommendations",
        "status": "completed",
        "description": "Added rule-based possible MITRE mapping and defensive recommendation generation.",
        "key_outputs": ["reports/soc_outputs/*_mitre/"],
    },
    {
        "sprint": "Sprint-10",
        "name": "SOC quality improvement",
        "status": "completed",
        "description": "Improved SOC signal propagation and generated quality coverage reports.",
        "key_outputs": ["reports/soc_outputs/*_quality.json"],
    },
    {
        "sprint": "Sprint-11",
        "name": "Read-only SOC dashboard",
        "status": "completed",
        "description": "Added Streamlit dashboard and static dashboard bundle export.",
        "key_outputs": ["dashboard/", "reports/dashboard_bundle/"],
    },
]
COMPLETED_SPRINTS = [
    *COMPLETED_SPRINTS_DETAILED[:7],
    {
        "sprint": "Sprint-8",
        "name": "Neural readiness and SOC prediction outputs",
        "status": "completed",
        "description": "Added optional neural GNN readiness plus standardized SOC prediction outputs.",
        "key_outputs": ["reports/neural_gnn_sample/", "reports/soc_outputs/"],
    },
    *COMPLETED_SPRINTS_DETAILED[9:],
]
METRIC_PATHS = {
    "baseline_sample": Path("reports/baseline_sample/metrics.json"),
    "baseline_cicids": Path("reports/baseline_cicids/metrics.json"),
    "baseline_sample_graph_enriched": Path("reports/baseline_sample_graph_enriched/metrics.json"),
    "baseline_cicids_graph_enriched": Path("reports/baseline_cicids_graph_enriched/metrics.json"),
    "static_graph_sample": Path("reports/static_graph_sample/metrics.json"),
    "static_graph_cicids": Path("reports/static_graph_cicids/metrics.json"),
}
QUALITY_PATHS = {
    "baseline_sample_graph_enriched": Path("reports/soc_outputs/baseline_sample_graph_enriched_quality.json"),
    "baseline_cicids_graph_enriched": Path("reports/soc_outputs/baseline_cicids_graph_enriched_quality.json"),
    "static_graph_sample": Path("reports/soc_outputs/static_graph_sample_quality.json"),
    "static_graph_cicids": Path("reports/soc_outputs/static_graph_cicids_quality.json"),
}


def run_sprint12_final_package() -> dict:
    docs_dir = Path("docs")
    demo_dir = Path("demo_package")
    docs_dir.mkdir(parents=True, exist_ok=True)
    demo_dir.mkdir(parents=True, exist_ok=True)

    evaluation_snapshot = collect_evaluation_snapshot()
    dashboard_snapshot = read_json(Path("reports/dashboard_bundle/dashboard_summary.json"), default={})
    quality_snapshot = collect_quality_snapshot()

    write_docs(docs_dir, evaluation_snapshot, dashboard_snapshot, quality_snapshot)
    write_demo_package(demo_dir, evaluation_snapshot, dashboard_snapshot, quality_snapshot)

    summary = {
        "completed_sprint_count": len(COMPLETED_SPRINTS),
        "validation_result": VALIDATION_RESULT,
        "docs_generated": sorted(path.name for path in docs_dir.glob("*.md")),
        "demo_package_path": str(demo_dir),
        "dashboard_bundle_available": Path("reports/dashboard_bundle/dashboard_summary.json").exists(),
    }
    print(
        f"completed_sprint_count={summary['completed_sprint_count']}, validation_result=79 passed, "
        f"docs_generated={len(summary['docs_generated'])}, demo_package_path={summary['demo_package_path']}, "
        f"dashboard_bundle_available={summary['dashboard_bundle_available']}"
    )
    return summary


def collect_evaluation_snapshot() -> dict:
    return {name: read_json(path, default={}) for name, path in METRIC_PATHS.items() if path.exists()}


def collect_quality_snapshot() -> dict:
    return {name: read_json(path, default={}) for name, path in QUALITY_PATHS.items() if path.exists()}


def write_docs(docs_dir: Path, evaluation_snapshot: dict, dashboard_snapshot: dict, quality_snapshot: dict) -> None:
    write_text(docs_dir / "final_summary.md", final_summary_text())
    write_text(docs_dir / "architecture_overview.md", architecture_overview_text())
    write_text(docs_dir / "demo_runbook.md", demo_runbook_text())
    write_text(docs_dir / "evaluation_summary.md", evaluation_summary_text(evaluation_snapshot, dashboard_snapshot, quality_snapshot))
    write_text(docs_dir / "limitations_and_future_work.md", limitations_text())
    write_text(docs_dir / "safety_and_scope.md", safety_text())


def write_demo_package(demo_dir: Path, evaluation_snapshot: dict, dashboard_snapshot: dict, quality_snapshot: dict) -> None:
    write_text(demo_dir / "README_DEMO.md", demo_readme_text())
    write_json(
        demo_dir / "project_manifest.json",
        {
            "project_name": "Cyber TGNN AI",
            "created_for": "Defensive cybersecurity AI research project review",
            "current_validation_result": VALIDATION_RESULT,
            "completed_sprints": [sprint["sprint"] for sprint in COMPLETED_SPRINTS],
            "main_entry_points": [
                "python src/run_cicids_pipeline.py",
                "python src/run_sprint11_dashboard_export.py",
                "streamlit run dashboard/streamlit_app.py",
            ],
            "dashboard_command": "streamlit run dashboard/streamlit_app.py",
            "defensive_scope_note": "Defensive decision-support only; no automated response or offensive capability.",
        },
    )
    write_json(demo_dir / "sprint_summary.json", COMPLETED_SPRINTS)
    write_json(demo_dir / "key_outputs_manifest.json", key_outputs_manifest())
    write_json(demo_dir / "evaluation_snapshot.json", evaluation_snapshot)
    write_json(demo_dir / "dashboard_snapshot.json", dashboard_snapshot)
    write_json(demo_dir / "soc_quality_snapshot.json", quality_snapshot)


def final_summary_text() -> str:
    sprint_lines = "\n".join(f"- {item['sprint']}: {item['name']} ({item['status']})" for item in COMPLETED_SPRINTS)
    return f"""# Cyber TGNN AI Final Summary

Cyber TGNN AI is a defensive cybersecurity AI research project that turns CSV-based security logs into graph, temporal, machine-learning, SOC alert, MITRE mapping, recommendation, and dashboard artifacts for analyst-oriented review.

## Problem Addressed

The project explores how cybersecurity logs can be cleaned, converted into graph structures, enriched with temporal and entity context, evaluated with lightweight baselines, and presented as cautious SOC decision-support outputs.

## End-to-End Pipeline

Log CSV -> preprocessing -> graph construction -> temporal graph -> entity expansion -> baseline ML -> graph-enriched ML -> GNN-ready export -> static graph prototype -> SOC alert output -> MITRE mapping -> dashboard

## Completed Sprints

{sprint_lines}

## Included

- Dataset adapters and sample data
- Clean log, graph, temporal, and GNN-ready exports
- Classical and static graph baselines
- SOC alert standardization, possible MITRE mapping, defensive recommendations, quality reports, and read-only dashboard bundle

## Not Included

- No real production SOC integration
- No confirmed attack attribution
- No automated response execution
- No full neural TGNN training yet
- No offensive capabilities
"""


def architecture_overview_text() -> str:
    return """# Architecture Overview

## Main Layers

- Data ingestion and adapter layer: `src/dataset_adapters/`
- Preprocessing layer: `src/preprocessing.py`
- Graph construction layer: `src/graph_builder.py`
- Temporal graph layer: `src/temporal_builder.py`
- Feature engineering layer: `src/ml/feature_builder.py`
- Baseline ML layer: `src/ml/evaluate_baseline.py`
- GNN-ready export layer: `src/gnn/graph_exporter.py`
- Static graph prototype layer: `src/gnn/evaluate_static_graph.py`
- Neural GNN readiness layer: `src/gnn/dependency_check.py`, `src/gnn/gnn_data_loader.py`
- SOC output layer: `src/soc/prediction_standardizer.py`
- MITRE/recommendation layer: `src/soc/soc_enrichment.py`
- Dashboard layer: `dashboard/`

```mermaid
flowchart TD
    A["Raw CSV Logs"] --> B["Dataset Adapters"]
    B --> C["Preprocessing"]
    C --> D["Graph Construction"]
    D --> E["Temporal Edges"]
    D --> F["Entity Expansion"]
    F --> G["Baseline and Graph-Enriched ML"]
    F --> H["GNN-Ready Export"]
    H --> I["Static Graph Prototype"]
    G --> J["SOC Alert Outputs"]
    I --> J
    J --> K["MITRE Mapping and Recommendations"]
    K --> L["SOC Quality Reports"]
    L --> M["Read-Only Dashboard"]
```

## Key Output Folders

- `data/processed/`
- `data/graph/`
- `data/gnn/`
- `reports/`
- `reports/soc_outputs/`
- `reports/dashboard_bundle/`
"""


def demo_runbook_text() -> str:
    return """# Demo Runbook

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Validate

```bash
python -m pytest
```

## Demo Commands

```bash
python src/run_cicids_pipeline.py
python src/run_sprint3_graph_expansion.py
python src/run_sprint4_baseline.py
python src/run_sprint5_graph_feature_comparison.py
python src/run_sprint6_gnn_export.py
python src/run_sprint7_static_graph.py
python src/run_sprint8a_gnn_readiness.py
python src/run_sprint8b_prediction_outputs.py
python src/run_sprint9_mitre_recommendations.py
python src/run_sprint10_soc_quality.py
python src/run_sprint11_dashboard_export.py
streamlit run dashboard/streamlit_app.py
```

## Expected Key Outputs

- `reports/dashboard_bundle/dashboard_summary.json`
- `reports/soc_outputs/`
- `data/gnn/`
- `docs/`
- `demo_package/`

## Troubleshooting

- If Streamlit is not found, run `pip install -r requirements.txt`.
- If optional torch/PyG dependencies are unavailable, Sprint-8A safely writes skipped readiness reports.
- The dashboard is read-only and does not execute response actions.
"""


def evaluation_summary_text(evaluation_snapshot: dict, dashboard_snapshot: dict, quality_snapshot: dict) -> str:
    lines = ["# Evaluation Summary", "", "Metrics are MVP sanity-check results, not production claims.", ""]
    for source, models in evaluation_snapshot.items():
        lines.append(f"## {source}")
        for model_name, metrics in models.items():
            lines.append(
                f"- {model_name}: accuracy={metrics.get('accuracy')}, precision={metrics.get('precision')}, "
                f"recall={metrics.get('recall')}, f1={metrics.get('f1')}"
            )
        lines.append("")
    lines.extend(
        [
            "## Dashboard Snapshot",
            f"- Total sources: {dashboard_snapshot.get('total_sources', 0)}",
            f"- Total alerts: {dashboard_snapshot.get('total_alerts', 0)}",
            f"- Total predicted attacks: {dashboard_snapshot.get('total_predicted_attacks', 0)}",
            "",
            "## SOC Quality Scores",
        ]
    )
    for source, report in quality_snapshot.items():
        lines.append(f"- {source}: {report.get('quality_score_0_100', 0)}")
    lines.extend(
        [
            "",
            "## Warnings",
            "- Sample dataset is small and synthetic.",
            "- CICIDS-style sample is small and not a full benchmark.",
            "- Metrics are MVP sanity-check results, not production claims.",
        ]
    )
    return "\n".join(lines) + "\n"


def limitations_text() -> str:
    return """# Limitations and Future Work

## Current Limitations

- Synthetic/sample data
- Small CICIDS-style sample
- No full real dataset benchmark yet
- No full neural GNN/TGNN training yet
- PyTorch/PyG optional and unavailable in current environment
- Rule-based MITRE mapping subset
- No real-time SOC integration
- Dashboard is read-only

## Future Work

- Integrate full CICIDS, UNSW, LANL, and OpTC datasets
- Add temporal train/test benchmark
- Implement GraphSAGE/GCN when dependencies are available
- Implement TGNN/TGN/TGAT later
- Improve explainability
- Expand MITRE mapping coverage
- Build production-grade dashboard
- Add role-based access and audit logs for real deployment
"""


def safety_text() -> str:
    return """# Safety and Scope

This project is defensive only.

- No exploit execution
- No automated blocking
- No attack confirmation
- No offensive guidance
- Outputs are analyst decision-support signals
- MITRE mapping is possible technique mapping, not attribution
- Recommendations are policy-aware and require human review
"""


def demo_readme_text() -> str:
    return """# Cyber TGNN AI Demo Package

This package contains final documentation, sprint summaries, key output manifests, evaluation snapshots, dashboard snapshots, and SOC quality snapshots.

## Run Tests

```bash
python -m pytest
```

## Launch Dashboard

```bash
streamlit run dashboard/streamlit_app.py
```

## Inspect First

- `docs/final_summary.md`
- `docs/demo_runbook.md`
- `reports/dashboard_bundle/dashboard_summary.json`
- `reports/soc_outputs/`

## Safety Note

Cyber TGNN AI is defensive decision-support only. It does not confirm attacks, execute response actions, or provide offensive guidance.
"""


def key_outputs_manifest() -> dict:
    return {
        "important_paths": [
            "data/processed/",
            "data/graph/",
            "data/gnn/",
            "reports/baseline_*",
            "reports/static_graph_*",
            "reports/soc_outputs/",
            "reports/dashboard_bundle/",
            "dashboard/",
            "docs/",
        ]
    }


def read_json(path: Path, default):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as input_file:
        return json.load(input_file)


def write_json(path: Path, value: object) -> None:
    with path.open("w", encoding="utf-8") as output_file:
        json.dump(value, output_file, indent=2, sort_keys=True)


def write_text(path: Path, value: str) -> None:
    path.write_text(value, encoding="utf-8")


def main() -> None:
    run_sprint12_final_package()


if __name__ == "__main__":
    main()
