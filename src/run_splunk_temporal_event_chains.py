from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from correlation.temporal_event_linker import (
    CAUTION,
    build_candidate_event_chains,
    build_event_event_graph_edges,
    build_temporal_event_links,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = PROJECT_ROOT / "data" / "raw" / "splunk_attack_data" / "dataset_manifest.json"
DEFAULT_PROCESSED_ROOT = PROJECT_ROOT / "data" / "processed" / "splunk_attack_data"
DEFAULT_GRAPH_ROOT = PROJECT_ROOT / "data" / "graph" / "splunk_attack_data"
DEFAULT_OUTPUT_ROOT = PROJECT_ROOT / "reports" / "splunk_temporal_event_chains"
DEFAULT_EVENT_GRAPH_ROOT = PROJECT_ROOT / "data" / "graph" / "splunk_temporal_event_chains"


def _write_timeline(path: Path, chain_summary: pd.DataFrame, membership: pd.DataFrame) -> None:
    lines = ["# Candidate Temporal Event Chains", "", CAUTION, ""]
    for chain in chain_summary.head(20).itertuples(index=False):
        lines.extend(
            [
                f"## {chain.chain_id}",
                "",
                f"- Candidate score: {chain.candidate_chain_score}",
                f"- Events: {chain.event_count}",
                f"- Duration: {chain.duration_seconds} seconds",
                f"- Behavior transitions: {chain.behavior_transitions or 'none'}",
                f"- Shared entity types: {chain.shared_entity_types}",
                f"- Interpretation: {chain.analyst_summary}",
                "",
            ]
        )
        events = membership[membership["chain_id"] == chain.chain_id].head(25)
        for event in events.itertuples(index=False):
            lines.append(f"- {event.timestamp}: {event.event_id} [{event.event_type}] on {event.host}")
        lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _run_scenario(
    config: dict[str, str],
    processed_root: Path,
    graph_root: Path,
    output_root: Path,
    event_graph_root: Path,
    max_window_minutes: int,
    minimum_link_score: float,
    minimum_chain_link_score: float,
    reuse_links: bool,
) -> dict[str, object]:
    scenario_id = config["scenario_id"]
    clean_path = processed_root / scenario_id / "clean_events.csv"
    node_path = graph_root / scenario_id / "node_table.csv"
    edge_path = graph_root / scenario_id / "edge_table.csv"
    missing = [str(path) for path in (clean_path, node_path, edge_path) if not path.exists()]
    if missing:
        return {"scenario_id": scenario_id, "skipped": True, "missing_files": missing}

    clean = pd.read_csv(clean_path)
    nodes = pd.read_csv(node_path)
    edges = pd.read_csv(edge_path)
    scenario_output = output_root / scenario_id
    existing_links = scenario_output / "temporal_event_links.csv"
    if reuse_links and existing_links.exists():
        links = pd.read_csv(existing_links)
    else:
        links = build_temporal_event_links(
            clean,
            nodes,
            edges,
            max_window_minutes=max_window_minutes,
            minimum_link_score=minimum_link_score,
        )
    membership, chains = build_candidate_event_chains(
        clean,
        links,
        minimum_chain_link_score=minimum_chain_link_score,
    )
    event_edges = build_event_event_graph_edges(links)

    scenario_graph = event_graph_root / scenario_id
    scenario_output.mkdir(parents=True, exist_ok=True)
    scenario_graph.mkdir(parents=True, exist_ok=True)
    links.to_csv(scenario_output / "temporal_event_links.csv", index=False)
    membership.to_csv(scenario_output / "candidate_chain_events.csv", index=False)
    chains.to_csv(scenario_output / "candidate_chain_summary.csv", index=False)
    event_edges.to_csv(scenario_graph / "event_event_edge_table.csv", index=False)
    _write_timeline(scenario_output / "candidate_chain_timelines.md", chains, membership)

    linked_events = set(links["source_event_id"]) | set(links["target_event_id"]) if not links.empty else set()
    summary = {
        "scenario_id": scenario_id,
        "scenario_mitre_context": config.get("mitre_technique", "unknown"),
        "total_events": int(len(clean)),
        "temporal_event_links": int(len(links)),
        "linked_event_count": int(len(linked_events)),
        "linked_event_ratio": round(len(linked_events) / len(clean), 4) if len(clean) else 0.0,
        "candidate_chain_count": int(len(chains)),
        "largest_candidate_chain_events": int(chains["event_count"].max()) if not chains.empty else 0,
        "average_link_score": round(float(links["link_score"].mean()), 3) if not links.empty else 0.0,
        "behavior_transition_links": int(
            (~links["behavior_transition"].isin(["none", "repeated_behavior"])).sum()
        )
        if not links.empty
        else 0,
        "repeated_behavior_links": int(links["behavior_transition"].eq("repeated_behavior").sum()) if not links.empty else 0,
        "high_signal_entity_links": int(
            links["shared_entity_types"].str.contains("Process|File|Domain|User|IP", regex=True).sum()
        )
        if not links.empty
        else 0,
        "caution": CAUTION,
    }
    (scenario_output / "scenario_chain_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"scenario={scenario_id}; events={summary['total_events']}; links={summary['temporal_event_links']}; "
        f"chains={summary['candidate_chain_count']}; linked_ratio={summary['linked_event_ratio']}"
    )
    return summary


def run_splunk_temporal_event_chains(
    manifest_path: str | Path = DEFAULT_MANIFEST,
    processed_root: str | Path = DEFAULT_PROCESSED_ROOT,
    graph_root: str | Path = DEFAULT_GRAPH_ROOT,
    output_root: str | Path = DEFAULT_OUTPUT_ROOT,
    event_graph_root: str | Path = DEFAULT_EVENT_GRAPH_ROOT,
    max_window_minutes: int = 30,
    minimum_link_score: float = 40.0,
    minimum_chain_link_score: float = 50.0,
    reuse_links: bool = False,
) -> dict[str, object]:
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    processed_root, graph_root = Path(processed_root), Path(graph_root)
    output_root, event_graph_root = Path(output_root), Path(event_graph_root)
    output_root.mkdir(parents=True, exist_ok=True)
    summaries = [
        _run_scenario(
            config,
            processed_root,
            graph_root,
            output_root,
            event_graph_root,
            max_window_minutes,
            minimum_link_score,
            minimum_chain_link_score,
            reuse_links,
        )
        for config in manifest["files"]
    ]
    completed = [item for item in summaries if not item.get("skipped")]
    result = {
        "scenario_count": len(completed),
        "total_events": sum(item["total_events"] for item in completed),
        "total_temporal_event_links": sum(item["temporal_event_links"] for item in completed),
        "total_linked_events": sum(item["linked_event_count"] for item in completed),
        "total_candidate_chains": sum(item["candidate_chain_count"] for item in completed),
        "max_window_minutes": max_window_minutes,
        "minimum_link_score": minimum_link_score,
        "minimum_chain_link_score": minimum_chain_link_score,
        "event_level_ground_truth_available": False,
        "scenarios": summaries,
        "caution": CAUTION,
    }
    (output_root / "pipeline_chain_summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build explicit entity-aware temporal event links for Splunk scenarios.")
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    parser.add_argument("--max-window-minutes", type=int, default=30)
    parser.add_argument("--minimum-link-score", type=float, default=40.0)
    parser.add_argument("--minimum-chain-link-score", type=float, default=50.0)
    parser.add_argument("--reuse-links", action="store_true", help="Reuse existing temporal event links and rebuild chain reports.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    summary = run_splunk_temporal_event_chains(
        manifest_path=args.manifest,
        max_window_minutes=args.max_window_minutes,
        minimum_link_score=args.minimum_link_score,
        minimum_chain_link_score=args.minimum_chain_link_score,
        reuse_links=args.reuse_links,
    )
    print(json.dumps({key: value for key, value in summary.items() if key != "scenarios"}, indent=2))
