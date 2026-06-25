from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from apt_like import (
    build_candidate_chains,
    generate_apt_like_graph_tables,
    generate_apt_like_summary,
    map_cluster_events_to_stages,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_UNIFIED_EVENTS = PROJECT_ROOT / "reports" / "lab_correlation" / "unified_events.csv"
DEFAULT_PAIRWISE = PROJECT_ROOT / "reports" / "lab_correlation" / "pairwise_correlations.csv"
DEFAULT_CLUSTER_EVENTS = PROJECT_ROOT / "reports" / "lab_correlation" / "correlation_cluster_events.csv"
DEFAULT_CLUSTER_SUMMARY = PROJECT_ROOT / "reports" / "lab_correlation" / "correlation_cluster_summary.csv"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "apt_like_correlation"
DEFAULT_GRAPH_OUTPUT_DIR = PROJECT_ROOT / "data" / "graph" / "apt_like"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def _missing(paths: list[Path]) -> list[str]:
    return [str(path) for path in paths if not path.exists()]


def _write_reports(
    output_dir: Path,
    graph_output_dir: Path,
    event_stage_df: pd.DataFrame,
    chain_events_df: pd.DataFrame,
    chain_summary_df: pd.DataFrame,
    apt_summary: dict,
    cluster_events_df: pd.DataFrame,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    graph_output_dir.mkdir(parents=True, exist_ok=True)

    event_stage_df.to_csv(output_dir / "event_stage_mappings.csv", index=False)
    chain_events_df.to_csv(output_dir / "candidate_chain_events.csv", index=False)
    chain_summary_df.to_csv(output_dir / "candidate_chain_summary.csv", index=False)
    _write_json(output_dir / "apt_like_summary.json", apt_summary)
    chain_summary_df.sort_values("chain_confidence_score", ascending=False).head(10).to_csv(
        output_dir / "top_candidate_chains.csv",
        index=False,
    )

    _summary_count_csv(chain_summary_df, "missing_evidence", "missing_evidence").to_csv(
        output_dir / "missing_evidence_summary.csv",
        index=False,
    )
    _summary_count_csv(chain_summary_df, "alternative_explanation", "alternative_explanation").to_csv(
        output_dir / "alternative_explanations_summary.csv",
        index=False,
    )
    _write_timeline_markdown(output_dir / "analyst_investigation_timelines.md", chain_summary_df)

    node_df, edge_df, membership_df = generate_apt_like_graph_tables(
        cluster_events_df,
        event_stage_df,
        chain_events_df,
        chain_summary_df,
    )
    node_df.to_csv(graph_output_dir / "apt_like_node_table.csv", index=False)
    edge_df.to_csv(graph_output_dir / "apt_like_edge_table.csv", index=False)
    membership_df.to_csv(graph_output_dir / "apt_like_chain_membership.csv", index=False)


def _summary_count_csv(df: pd.DataFrame, column: str, output_column: str) -> pd.DataFrame:
    counts = {}
    if column not in df.columns:
        return pd.DataFrame(columns=[output_column, "count"])
    for value in df[column].dropna():
        for item in str(value).split("|"):
            if item:
                counts[item] = counts.get(item, 0) + 1
    return pd.DataFrame(
        [{output_column: key, "count": value} for key, value in sorted(counts.items(), key=lambda item: (-item[1], item[0]))],
        columns=[output_column, "count"],
    )


def _write_timeline_markdown(path: Path, chain_summary_df: pd.DataFrame) -> None:
    lines = ["# Analyst Investigation Timelines", ""]
    if chain_summary_df.empty:
        lines.append("No candidate chains were generated.")
    for _, row in chain_summary_df.sort_values("chain_confidence_score", ascending=False).iterrows():
        lines.extend(
            [
                f"## {row['chain_id']}",
                "",
                f"- Level: {row['chain_level']}",
                f"- Score: {row['chain_confidence_score']}",
                f"- Timeline: {row['concise_timeline']}",
                f"- Strongest evidence: {row['strongest_evidence']}",
                f"- Weakest evidence: {row['weakest_evidence']}",
                f"- Missing evidence: {row['missing_evidence']}",
                f"- Alternative explanations: {row['alternative_explanations']}",
                f"- Recommended checks: {row['recommended_analyst_checks']}",
                f"- Caution: {row['caution']}",
                "",
            ]
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def run_apt_like_correlation(
    unified_events: str | Path = DEFAULT_UNIFIED_EVENTS,
    pairwise_correlations: str | Path = DEFAULT_PAIRWISE,
    cluster_events: str | Path = DEFAULT_CLUSTER_EVENTS,
    cluster_summary: str | Path = DEFAULT_CLUSTER_SUMMARY,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    graph_output_dir: str | Path = DEFAULT_GRAPH_OUTPUT_DIR,
    max_chain_window_minutes: int = 240,
    minimum_stage_score: float = 40.0,
) -> dict[str, object]:
    unified_events = Path(unified_events)
    pairwise_correlations = Path(pairwise_correlations)
    cluster_events = Path(cluster_events)
    cluster_summary = Path(cluster_summary)
    output_dir = Path(output_dir)
    graph_output_dir = Path(graph_output_dir)
    missing = _missing([unified_events, pairwise_correlations, cluster_events, cluster_summary])
    if missing:
        payload = {"skipped": True, "reason": "missing_sprint22_inputs", "missing_files": missing}
        _write_json(output_dir / "skipped_missing_files.json", payload)
        print("skipped=True")
        print(f"missing_files={missing}")
        return payload

    cluster_events_df = pd.read_csv(cluster_events)
    cluster_summary_df = pd.read_csv(cluster_summary)
    event_stage_df = map_cluster_events_to_stages(cluster_events_df)
    chain_events_df, chain_summary_df = build_candidate_chains(
        cluster_events_df,
        event_stage_df,
        cluster_summary_df,
        max_chain_window_minutes=max_chain_window_minutes,
        minimum_stage_score=minimum_stage_score,
    )
    apt_summary = generate_apt_like_summary(cluster_events_df, event_stage_df, chain_events_df, chain_summary_df)
    _write_reports(output_dir, graph_output_dir, event_stage_df, chain_events_df, chain_summary_df, apt_summary, cluster_events_df)

    for key in [
        "total_clusters_evaluated",
        "total_events_evaluated",
        "total_candidate_chains",
        "multi_source_chain_count",
        "high_or_critical_chain_count",
    ]:
        print(f"{key}={apt_summary[key]}")
    print(f"output_dir={output_dir}")
    return apt_summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-23 APT-like candidate chain correlation.")
    parser.add_argument("--unified-events", default=str(DEFAULT_UNIFIED_EVENTS))
    parser.add_argument("--pairwise-correlations", default=str(DEFAULT_PAIRWISE))
    parser.add_argument("--cluster-events", default=str(DEFAULT_CLUSTER_EVENTS))
    parser.add_argument("--cluster-summary", default=str(DEFAULT_CLUSTER_SUMMARY))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--graph-output-dir", default=str(DEFAULT_GRAPH_OUTPUT_DIR))
    parser.add_argument("--max-chain-window-minutes", type=int, default=240)
    parser.add_argument("--minimum-stage-score", type=float, default=40.0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_apt_like_correlation(
        unified_events=args.unified_events,
        pairwise_correlations=args.pairwise_correlations,
        cluster_events=args.cluster_events,
        cluster_summary=args.cluster_summary,
        output_dir=args.output_dir,
        graph_output_dir=args.graph_output_dir,
        max_chain_window_minutes=args.max_chain_window_minutes,
        minimum_stage_score=args.minimum_stage_score,
    )


if __name__ == "__main__":
    main()
