from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from correlation import (
    build_correlation_clusters,
    build_correlation_event_table,
    compute_pairwise_correlations,
    generate_correlation_graph_tables,
    generate_correlation_summary,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CLEAN_LOGS = PROJECT_ROOT / "data" / "processed" / "lab_clean_logs.csv"
DEFAULT_EDGE_TABLE = PROJECT_ROOT / "data" / "graph" / "lab" / "edge_table.csv"
DEFAULT_TEMPORAL_EDGES = PROJECT_ROOT / "data" / "graph" / "lab" / "temporal_edges.csv"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "lab_correlation"
DEFAULT_GRAPH_OUTPUT_DIR = PROJECT_ROOT / "data" / "graph" / "lab_correlation"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def _missing_inputs(paths: list[Path]) -> list[str]:
    return [str(path) for path in paths if path is not None and not path.exists()]


def _write_reports(
    output_dir: Path,
    graph_output_dir: Path,
    events_df: pd.DataFrame,
    correlations_df: pd.DataFrame,
    cluster_events_df: pd.DataFrame,
    cluster_summary_df: pd.DataFrame,
    summary: dict,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    graph_output_dir.mkdir(parents=True, exist_ok=True)

    events_df.to_csv(output_dir / "unified_events.csv", index=False)
    correlations_df.to_csv(output_dir / "pairwise_correlations.csv", index=False)
    cluster_events_df.to_csv(output_dir / "correlation_cluster_events.csv", index=False)
    cluster_summary_df.to_csv(output_dir / "correlation_cluster_summary.csv", index=False)
    _write_json(output_dir / "correlation_summary.json", summary)

    pd.DataFrame(summary.get("top_entities", [])).to_csv(output_dir / "top_correlated_entities.csv", index=False)
    pd.DataFrame(summary.get("top_sequence_rules", [])).to_csv(output_dir / "top_sequence_patterns.csv", index=False)

    node_df, edge_df, cluster_graph_df = generate_correlation_graph_tables(events_df, correlations_df, cluster_events_df)
    node_df.to_csv(graph_output_dir / "correlation_node_table.csv", index=False)
    edge_df.to_csv(graph_output_dir / "correlation_edge_table.csv", index=False)
    cluster_graph_df.to_csv(graph_output_dir / "correlation_clusters.csv", index=False)


def run_multi_source_correlation(
    clean_logs: str | Path = DEFAULT_CLEAN_LOGS,
    edge_table: str | Path | None = DEFAULT_EDGE_TABLE,
    temporal_edges: str | Path | None = DEFAULT_TEMPORAL_EDGES,
    max_window_minutes: int = 60,
    minimum_pair_score: float = 30.0,
    minimum_cluster_edge_score: float = 50.0,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    graph_output_dir: str | Path = DEFAULT_GRAPH_OUTPUT_DIR,
) -> dict[str, object]:
    clean_logs = Path(clean_logs)
    edge_table = Path(edge_table) if edge_table else None
    temporal_edges = Path(temporal_edges) if temporal_edges else None
    output_dir = Path(output_dir)
    graph_output_dir = Path(graph_output_dir)

    missing = _missing_inputs([clean_logs, edge_table, temporal_edges])
    if missing:
        payload = {
            "skipped": True,
            "reason": "missing_lab_correlation_inputs",
            "missing_files": missing,
        }
        _write_json(output_dir / "skipped_missing_files.json", payload)
        print(f"skipped=True")
        print(f"missing_files={missing}")
        return payload

    events_df = build_correlation_event_table(clean_logs, edge_table, temporal_edges)
    correlations_df = compute_pairwise_correlations(events_df, max_window_minutes, minimum_pair_score)
    cluster_events_df, cluster_summary_df = build_correlation_clusters(
        events_df,
        correlations_df,
        minimum_edge_score=minimum_cluster_edge_score,
    )
    summary = generate_correlation_summary(events_df, correlations_df, cluster_summary_df)
    _write_reports(output_dir, graph_output_dir, events_df, correlations_df, cluster_events_df, cluster_summary_df, summary)

    for key in [
        "total_events",
        "total_pairwise_correlations",
        "total_clusters",
        "multi_source_cluster_count",
        "high_or_critical_cluster_count",
    ]:
        print(f"{key}={summary[key]}")
    print(f"output_dir={output_dir}")
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-22 multi-source lab telemetry correlation.")
    parser.add_argument("--clean-logs", default=str(DEFAULT_CLEAN_LOGS))
    parser.add_argument("--edge-table", default=str(DEFAULT_EDGE_TABLE))
    parser.add_argument("--temporal-edges", default=str(DEFAULT_TEMPORAL_EDGES))
    parser.add_argument("--max-window-minutes", type=int, default=60)
    parser.add_argument("--minimum-pair-score", type=float, default=30.0)
    parser.add_argument("--minimum-cluster-edge-score", type=float, default=50.0)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--graph-output-dir", default=str(DEFAULT_GRAPH_OUTPUT_DIR))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_multi_source_correlation(
        clean_logs=args.clean_logs,
        edge_table=args.edge_table,
        temporal_edges=args.temporal_edges,
        max_window_minutes=args.max_window_minutes,
        minimum_pair_score=args.minimum_pair_score,
        minimum_cluster_edge_score=args.minimum_cluster_edge_score,
        output_dir=args.output_dir,
        graph_output_dir=args.graph_output_dir,
    )


if __name__ == "__main__":
    main()
