from __future__ import annotations

import pandas as pd

from .chain_scoring import score_candidate_chain
from .chain_summary import CAUTION, alternative_explanations_for_chain, generate_analyst_timeline, missing_evidence_for_stages
from .stage_sequence_rules import match_stage_transition


def _join(values) -> str:
    return "|".join(sorted(set(str(value) for value in values if pd.notna(value) and str(value))))


def _split(value: object) -> list[str]:
    if value is None or pd.isna(value):
        return []
    return [item for item in str(value).split("|") if item]


def _chain_allowed(stage_rows: pd.DataFrame, transitions: list[dict]) -> bool:
    distinct_stages = stage_rows["candidate_stage"].nunique()
    source_count = stage_rows["telemetry_source"].nunique()
    return distinct_stages >= 2 and (source_count >= 2 or len(transitions) >= 1)


def _stage_transitions(stage_rows: pd.DataFrame) -> list[dict]:
    transitions = []
    ordered = stage_rows.sort_values("timestamp").drop_duplicates(["event_id", "candidate_stage"])
    records = ordered.to_dict("records")
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            delta_minutes = (pd.to_datetime(records[j]["timestamp"]) - pd.to_datetime(records[i]["timestamp"])).total_seconds() / 60
            rule = match_stage_transition(records[i]["candidate_stage"], records[j]["candidate_stage"], delta_minutes)
            if rule:
                transitions.append(rule)
    return transitions


def build_candidate_chains(
    cluster_events_df: pd.DataFrame,
    event_stage_df: pd.DataFrame,
    cluster_summary_df: pd.DataFrame,
    max_chain_window_minutes: int = 240,
    minimum_stage_score: float = 40.0,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    if event_stage_df.empty:
        return pd.DataFrame(), pd.DataFrame()

    events = cluster_events_df.copy()
    stages = event_stage_df[event_stage_df["stage_score"] >= minimum_stage_score].copy()
    stages["timestamp"] = pd.to_datetime(stages["timestamp"])
    event_context = events.set_index("event_id")
    chain_event_rows = []
    chain_summary_rows = []
    chain_index = 1

    for cluster_id, group in stages.groupby("cluster_id"):
        group = group.sort_values("timestamp")
        if group.empty:
            continue
        if (group["timestamp"].max() - group["timestamp"].min()).total_seconds() > max_chain_window_minutes * 60:
            continue
        transitions = _stage_transitions(group)
        if not _chain_allowed(group, transitions):
            continue
        chain_id = f"apt_like_chain:{chain_index:04d}"
        chain_index += 1

        enriched_rows = []
        for _, stage_row in group.iterrows():
            context = event_context.loc[stage_row["event_id"]].to_dict()
            enriched = {**context, **stage_row.to_dict()}
            enriched_rows.append(enriched)
        enriched_df = pd.DataFrame(enriched_rows).sort_values("timestamp")

        cluster_row = (
            cluster_summary_df[cluster_summary_df["cluster_id"] == cluster_id].iloc[0].to_dict()
            if not cluster_summary_df[cluster_summary_df["cluster_id"] == cluster_id].empty
            else {}
        )
        pair_scores = [float(cluster_row.get("average_pairwise_score", 0)), float(cluster_row.get("max_pairwise_score", 0))]
        score_payload = score_candidate_chain(enriched_df, pair_scores, len(transitions))
        stages_set = set(enriched_df["candidate_stage"])
        missing = missing_evidence_for_stages(stages_set, enriched_df["host"].nunique())
        alternatives = alternative_explanations_for_chain()
        timeline = generate_analyst_timeline(enriched_df, missing, alternatives)

        for order, (_, row) in enumerate(enriched_df.iterrows(), start=1):
            chain_event_rows.append(
                {
                    "chain_id": chain_id,
                    "cluster_id": cluster_id,
                    "stage_order": order,
                    "event_id": row["event_id"],
                    "timestamp": row["timestamp"],
                    "telemetry_source": row["telemetry_source"],
                    "candidate_stage": row["candidate_stage"],
                    "stage_score": row["stage_score"],
                    "evidence": row["evidence"],
                    "possible_mitre_tactics": row["possible_mitre_tactics"],
                }
            )

        first_seen = pd.to_datetime(enriched_df["timestamp"]).min()
        last_seen = pd.to_datetime(enriched_df["timestamp"]).max()
        chain_summary_rows.append(
            {
                "chain_id": chain_id,
                "cluster_id": cluster_id,
                "first_seen": first_seen,
                "last_seen": last_seen,
                "duration_seconds": int((last_seen - first_seen).total_seconds()),
                "event_count": int(enriched_df["event_id"].nunique()),
                "telemetry_sources": _join(enriched_df["telemetry_source"]),
                "candidate_stages": _join(enriched_df["candidate_stage"]),
                "observed_stage_count": int(enriched_df["candidate_stage"].nunique()),
                "stage_transition_rules": _join(rule["rule_id"] for rule in transitions),
                "possible_mitre_tactics": _join(tactic for value in enriched_df["possible_mitre_tactics"] for tactic in _split(value)),
                "involved_ips": _join(enriched_df["src_ip"]),
                "involved_users": _join(enriched_df["user"]),
                "involved_hosts": _join(enriched_df["host"]),
                "involved_paths": _join(enriched_df["request_path"]),
                "involved_processes": _join(enriched_df["process"]),
                **score_payload,
                "missing_evidence": "|".join(missing),
                "alternative_explanation": "|".join(alternatives),
                "analyst_summary": timeline["concise_timeline"],
                "caution_note": CAUTION,
                **timeline,
            }
        )

    return pd.DataFrame(chain_event_rows), pd.DataFrame(chain_summary_rows)


def generate_apt_like_graph_tables(
    cluster_events_df: pd.DataFrame,
    event_stage_df: pd.DataFrame,
    chain_events_df: pd.DataFrame,
    chain_summary_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    nodes = {}
    edges = []

    def add_node(node_id: str, node_type: str, raw_value: str) -> None:
        nodes[node_id] = {"node_id": node_id, "node_type": node_type, "raw_value": raw_value}

    for _, row in cluster_events_df.iterrows():
        add_node(f"event:{row['event_id']}", "Event", row["event_id"])
        for entity_type, column, node_type in [
            ("ip", "src_ip", "IP"),
            ("user", "user", "User"),
            ("host", "host", "Host"),
            ("path", "request_path", "Path"),
            ("process", "process", "Process"),
        ]:
            value = str(row.get(column, ""))
            if not value or value.startswith("unknown_"):
                continue
            add_node(f"{entity_type}:{value}", node_type, value)

    for _, row in event_stage_df.iterrows():
        stage_node = f"stage:{row['candidate_stage']}"
        add_node(stage_node, "CandidateStage", row["candidate_stage"])
        edges.append({"source": f"event:{row['event_id']}", "target": stage_node, "edge_type": "EVENT_MAY_INDICATE_STAGE", "weight": row["stage_score"]})
        for tactic in _split(row.get("possible_mitre_tactics")):
            tactic_node = f"mitre_tactic:{tactic}"
            add_node(tactic_node, "MITRETactic", tactic)
            edges.append({"source": stage_node, "target": tactic_node, "edge_type": "STAGE_MAY_MAP_TO_MITRE_TACTIC", "weight": 1.0})

    for _, row in chain_summary_df.iterrows():
        chain_node = f"chain:{row['chain_id']}"
        add_node(chain_node, "CandidateChain", row["chain_id"])
        for stage in _split(row.get("candidate_stages")):
            edges.append({"source": chain_node, "target": f"stage:{stage}", "edge_type": "STAGE_POSSIBLY_PRECEDES_STAGE", "weight": row["chain_confidence_score"]})
        for column, entity_type in [
            ("involved_ips", "ip"),
            ("involved_users", "user"),
            ("involved_hosts", "host"),
            ("involved_paths", "path"),
            ("involved_processes", "process"),
        ]:
            for value in _split(row.get(column)):
                edges.append({"source": chain_node, "target": f"{entity_type}:{value}", "edge_type": "CHAIN_INVOLVES_ENTITY", "weight": 1.0})

    for _, row in chain_events_df.iterrows():
        edges.append({"source": f"event:{row['event_id']}", "target": f"chain:{row['chain_id']}", "edge_type": "EVENT_BELONGS_TO_CANDIDATE_CHAIN", "weight": 1.0})

    node_df = pd.DataFrame(nodes.values(), columns=["node_id", "node_type", "raw_value"]).sort_values("node_id")
    edge_df = pd.DataFrame(edges, columns=["source", "target", "edge_type", "weight"])
    membership_df = chain_events_df[["chain_id", "cluster_id", "event_id", "candidate_stage", "timestamp"]].copy() if not chain_events_df.empty else pd.DataFrame(columns=["chain_id", "cluster_id", "event_id", "candidate_stage", "timestamp"])
    return node_df, edge_df, membership_df
