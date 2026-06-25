from __future__ import annotations

from pathlib import Path

from anomaly.graph_temporal_anomaly import build_anomaly_dataset, compute_anomaly_scores, write_anomaly_outputs


PROJECT_ROOT = Path(__file__).resolve().parents[1]


DATASETS = [
    {
        "source_name": "cloudflare",
        "clean_logs": PROJECT_ROOT / "data" / "processed" / "cloudflare_clean_logs.csv",
        "edge_table": PROJECT_ROOT / "data" / "graph" / "cloudflare" / "edge_table.csv",
        "temporal_edges": PROJECT_ROOT / "data" / "graph" / "cloudflare" / "temporal_edges.csv",
        "tgnn_features": PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "tgnn_memory_features.csv",
        "triage_output": PROJECT_ROOT / "reports" / "tgnn_cloudflare" / "cloudflare_tgnn_triage_output.csv",
        "output_dir": PROJECT_ROOT / "reports" / "anomaly_cloudflare",
    },
    {
        "source_name": "sample",
        "clean_logs": PROJECT_ROOT / "data" / "processed" / "clean_logs.csv",
        "edge_table": PROJECT_ROOT / "data" / "graph" / "edge_table.csv",
        "temporal_edges": PROJECT_ROOT / "data" / "graph" / "temporal_edges.csv",
        "tgnn_features": None,
        "triage_output": None,
        "output_dir": PROJECT_ROOT / "reports" / "anomaly_sample",
    },
    {
        "source_name": "cicids",
        "clean_logs": PROJECT_ROOT / "data" / "processed" / "cicids_clean_logs.csv",
        "edge_table": PROJECT_ROOT / "data" / "graph" / "cicids" / "edge_table.csv",
        "temporal_edges": PROJECT_ROOT / "data" / "graph" / "cicids" / "temporal_edges.csv",
        "tgnn_features": None,
        "triage_output": None,
        "output_dir": PROJECT_ROOT / "reports" / "anomaly_cicids",
    },
]


def _required_files_exist(config: dict) -> bool:
    required = [config["clean_logs"], config["edge_table"], config["temporal_edges"]]
    missing = [path for path in required if not Path(path).exists()]
    if missing:
        print(f"source_name={config['source_name']}; skipped=True; missing={','.join(str(path) for path in missing)}")
        return False
    return True


def run_dataset(config: dict) -> dict | None:
    if not _required_files_exist(config):
        return None

    dataset = build_anomaly_dataset(
        clean_logs_path=config["clean_logs"],
        edge_table_path=config["edge_table"],
        temporal_edges_path=config["temporal_edges"],
        tgnn_features_path=config.get("tgnn_features"),
        source_name=config["source_name"],
        triage_output_path=config.get("triage_output"),
    )
    scored = compute_anomaly_scores(dataset)
    result = write_anomaly_outputs(scored, config["output_dir"], config["source_name"])
    print(
        "source_name={source_name}; total_events={total_events}; average_anomaly_score={average_anomaly_score}; "
        "high_or_critical_count={high_or_critical_count}; output_dir={output_dir}".format(
            source_name=config["source_name"],
            **result,
        )
    )
    return result


def main() -> list[dict]:
    results = []
    for config in DATASETS:
        result = run_dataset(config)
        if result is not None:
            results.append(result)
    return results


if __name__ == "__main__":
    main()

