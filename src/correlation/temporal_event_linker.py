from __future__ import annotations

import math
from collections import defaultdict, deque

import pandas as pd


CAUTION = (
    "This link represents temporal and entity continuity for analyst triage. "
    "It is not a confirmed attack chain, common-actor attribution, or proof of compromise."
)

LINK_COLUMNS = [
    "source_event_id",
    "target_event_id",
    "source_timestamp",
    "target_timestamp",
    "time_delta_seconds",
    "link_score",
    "link_level",
    "entity_continuity_score",
    "temporal_proximity_score",
    "behavior_transition_score",
    "graph_relation_score",
    "shared_entity_ids",
    "shared_entity_types",
    "behavior_transition",
    "link_reasons",
    "caution_note",
]

ENTITY_WEIGHTS = {
    "Process": 100.0,
    "File": 80.0,
    "Domain": 75.0,
    "Path": 75.0,
    "User": 70.0,
    "IP": 65.0,
    "Binary": 40.0,
    "Host": 15.0,
}

HIGH_SIGNAL_TYPES = {"Process", "File", "Domain", "Path", "User", "IP"}

TRANSITIONS = {
    ("failed_login", "login"): (90.0, "authentication_failure_to_success"),
    ("login", "process_create"): (75.0, "access_to_process_execution"),
    ("process_create", "file_create"): (75.0, "process_execution_to_file_activity"),
    ("process_create", "network_connection"): (85.0, "process_execution_to_network_activity"),
    ("process_create", "dns_query"): (75.0, "process_execution_to_name_resolution"),
    ("dns_query", "network_connection"): (80.0, "name_resolution_to_network_activity"),
    ("process_create", "process_access"): (80.0, "process_execution_to_process_interaction"),
    ("process_access", "process_create"): (60.0, "process_interaction_to_process_execution"),
    ("file_create", "process_create"): (55.0, "file_activity_to_process_execution"),
    ("process_create", "process_terminate"): (50.0, "process_execution_to_termination"),
}


def _level(score: float) -> str:
    if score >= 80:
        return "high"
    if score >= 60:
        return "elevated"
    return "contextual"


def _transition(source_type: str, target_type: str) -> tuple[float, str]:
    if (source_type, target_type) in TRANSITIONS:
        return TRANSITIONS[(source_type, target_type)]
    if source_type == target_type:
        return 20.0, "repeated_behavior"
    return 0.0, "none"


def _temporal_score(delta_seconds: float, max_window_seconds: float) -> float:
    return max(0.0, 100.0 * (1.0 - delta_seconds / max_window_seconds))


def _entity_score(shared_nodes: set[str], node_types: dict[str, str], frequencies: dict[str, int]) -> float:
    raw = 0.0
    for node_id in shared_nodes:
        weight = ENTITY_WEIGHTS.get(node_types.get(node_id, ""), 10.0)
        raw += weight / math.sqrt(max(1, frequencies.get(node_id, 1)))
    return min(100.0, raw)


def _relation_score(shared_types: set[str]) -> float:
    if "Process" in shared_types:
        return 100.0
    if shared_types.intersection({"File", "Domain"}):
        return 90.0
    if shared_types.intersection({"User", "IP"}):
        return 80.0
    if "Binary" in shared_types:
        return 60.0
    if "Host" in shared_types:
        return 20.0
    return 0.0


def _event_nodes(
    edge_table: pd.DataFrame,
    node_types: dict[str, str],
    excluded_nodes: set[str],
) -> dict[str, set[str]]:
    result: dict[str, set[str]] = defaultdict(set)
    for row in edge_table[["source_log_id", "source", "target"]].itertuples(index=False):
        for node_id in (str(row.source), str(row.target)):
            if node_types.get(node_id) != "Event" and node_id not in excluded_nodes:
                result[str(row.source_log_id)].add(node_id)
    return result


def build_temporal_event_links(
    clean_logs: pd.DataFrame,
    node_table: pd.DataFrame,
    edge_table: pd.DataFrame,
    max_window_minutes: int = 30,
    minimum_link_score: float = 40.0,
    max_history_per_entity: int = 3,
) -> pd.DataFrame:
    if max_window_minutes <= 0 or max_history_per_entity <= 0:
        raise ValueError("Temporal link window and entity history must be positive")
    required = {"source_log_id", "timestamp", "event_type"}
    if missing := required.difference(clean_logs.columns):
        raise ValueError(f"clean logs missing required columns: {sorted(missing)}")

    events = clean_logs.copy()
    events["timestamp"] = pd.to_datetime(events["timestamp"], format="mixed", errors="raise", utc=True)
    events = events.sort_values(["timestamp", "source_log_id"]).reset_index(drop=True)
    event_lookup = events.set_index("source_log_id")
    node_types = node_table.set_index("node_id")["node_type"].astype(str).to_dict()
    if "raw_value" in node_table.columns:
        raw_values = node_table.set_index("node_id")["raw_value"].astype(str).str.strip().str.lower().to_dict()
    else:
        raw_values = {}
    excluded_nodes = {
        str(node_id)
        for node_id in node_types
        if str(node_id).lower().startswith(("user:unknown", "ip:unknown", "host:unknown"))
        or (
            node_id in raw_values
            and raw_values[node_id] in {"unknown", "unknown_user", "unknown_ip", "unknown_host", "nan", "none", ""}
        )
    }
    nodes_by_event = _event_nodes(edge_table, node_types, excluded_nodes)
    frequencies: dict[str, int] = defaultdict(int)
    for nodes in nodes_by_event.values():
        for node_id in nodes:
            frequencies[node_id] += 1

    history: dict[str, deque[str]] = defaultdict(lambda: deque(maxlen=max_history_per_entity))
    max_window_seconds = float(max_window_minutes * 60)
    rows = []
    for event in events.itertuples(index=False):
        target_id = str(event.source_log_id)
        target_nodes = nodes_by_event.get(target_id, set())
        candidate_ids = {previous for node_id in target_nodes for previous in history[node_id]}
        target_type = str(event.event_type).lower()
        target_time = event.timestamp

        scored_candidates = []
        for source_id in candidate_ids:
            source = event_lookup.loc[source_id]
            delta_seconds = float((target_time - source["timestamp"]).total_seconds())
            if delta_seconds < 0 or delta_seconds > max_window_seconds:
                continue
            shared_nodes = nodes_by_event.get(source_id, set()).intersection(target_nodes)
            shared_types = {node_types.get(node_id, "Unknown") for node_id in shared_nodes}
            transition_score, transition_name = _transition(str(source["event_type"]).lower(), target_type)
            has_high_signal = bool(shared_types.intersection(HIGH_SIGNAL_TYPES))
            # A behavior transition on a busy host is insufficient by itself.
            # Require a discriminating entity so common-host background does not form giant chains.
            if not has_high_signal and "Binary" not in shared_types:
                continue

            entity_score = _entity_score(shared_nodes, node_types, frequencies)
            temporal_score = _temporal_score(delta_seconds, max_window_seconds)
            relation_score = _relation_score(shared_types)
            link_score = round(
                0.45 * entity_score
                + 0.25 * temporal_score
                + 0.20 * transition_score
                + 0.10 * relation_score,
                3,
            )
            if link_score < minimum_link_score:
                continue

            reasons = [f"shared {entity_type.lower()} entity" for entity_type in sorted(shared_types) if entity_type != "Unknown"]
            if transition_name != "none":
                reasons.append(f"behavior transition: {transition_name}")
            reasons.append(f"events occurred {int(delta_seconds)} seconds apart")
            scored_candidates.append(
                {
                    "source_event_id": source_id,
                    "target_event_id": target_id,
                    "source_timestamp": source["timestamp"].isoformat(),
                    "target_timestamp": target_time.isoformat(),
                    "time_delta_seconds": int(delta_seconds),
                    "link_score": link_score,
                    "link_level": _level(link_score),
                    "entity_continuity_score": round(entity_score, 3),
                    "temporal_proximity_score": round(temporal_score, 3),
                    "behavior_transition_score": transition_score,
                    "graph_relation_score": relation_score,
                    "shared_entity_ids": "|".join(sorted(shared_nodes)),
                    "shared_entity_types": "|".join(sorted(shared_types)),
                    "behavior_transition": transition_name,
                    "link_reasons": "; ".join(reasons),
                    "caution_note": CAUTION,
                }
            )

        rows.extend(sorted(scored_candidates, key=lambda item: (-item["link_score"], item["source_event_id"]))[:3])
        for node_id in target_nodes:
            history[node_id].append(target_id)

    return pd.DataFrame(rows, columns=LINK_COLUMNS)


class _UnionFind:
    def __init__(self, values: list[str]) -> None:
        self.parent = {value: value for value in values}

    def find(self, value: str) -> str:
        while self.parent[value] != value:
            self.parent[value] = self.parent[self.parent[value]]
            value = self.parent[value]
        return value

    def union(self, left: str, right: str) -> None:
        left_root, right_root = self.find(left), self.find(right)
        if left_root != right_root:
            self.parent[max(left_root, right_root)] = min(left_root, right_root)


def build_candidate_event_chains(
    clean_logs: pd.DataFrame,
    links: pd.DataFrame,
    minimum_chain_link_score: float = 50.0,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    events = clean_logs.copy()
    events["timestamp"] = pd.to_datetime(events["timestamp"], format="mixed", errors="raise", utc=True)
    event_ids = events["source_log_id"].astype(str).tolist()
    union_find = _UnionFind(event_ids)
    strong = links[links["link_score"] >= minimum_chain_link_score] if not links.empty else links
    for row in strong.itertuples(index=False):
        union_find.union(str(row.source_event_id), str(row.target_event_id))

    groups: dict[str, list[str]] = defaultdict(list)
    for event_id in event_ids:
        groups[union_find.find(event_id)].append(event_id)
    groups = {root: ids for root, ids in groups.items() if len(ids) >= 2}
    ordered_groups = sorted(groups.values(), key=lambda ids: (min(ids), len(ids)))
    event_to_chain = {
        event_id: f"candidate_chain:{chain_index:05d}"
        for chain_index, ids in enumerate(ordered_groups, start=1)
        for event_id in ids
    }

    membership = events[events["source_log_id"].astype(str).isin(event_to_chain)].copy()
    membership["chain_id"] = membership["source_log_id"].astype(str).map(event_to_chain)
    # Windows exports can already contain a numeric event_id column. The graph event
    # identity is the stable source_log_id, so assign it explicitly without duplicates.
    membership["event_id"] = membership["source_log_id"].astype(str)
    membership = membership[["chain_id", "event_id", "timestamp", "event_type", "user", "host", "src_ip", "dst_ip"]]

    summaries = []
    for chain_id, group in membership.groupby("chain_id"):
        ids = set(group["event_id"].astype(str))
        chain_links = strong[strong["source_event_id"].isin(ids) & strong["target_event_id"].isin(ids)]
        first_seen, last_seen = group["timestamp"].min(), group["timestamp"].max()
        transitions = sorted(set(chain_links["behavior_transition"]) - {"none"})
        shared_types = sorted({item for value in chain_links["shared_entity_types"] for item in str(value).split("|") if item})
        average_score = float(chain_links["link_score"].mean()) if not chain_links.empty else 0.0
        max_score = float(chain_links["link_score"].max()) if not chain_links.empty else 0.0
        confidence = min(79.0, round(0.55 * average_score + 0.25 * max_score + 2.0 * len(transitions) + min(10.0, len(group) / 5), 3))
        summaries.append(
            {
                "chain_id": chain_id,
                "first_seen": first_seen.isoformat(),
                "last_seen": last_seen.isoformat(),
                "duration_seconds": int((last_seen - first_seen).total_seconds()),
                "event_count": int(len(group)),
                "link_count": int(len(chain_links)),
                "observed_event_types": "|".join(sorted(set(group["event_type"].astype(str)))),
                "behavior_transitions": "|".join(transitions),
                "shared_entity_types": "|".join(shared_types),
                "average_link_score": round(average_score, 3),
                "max_link_score": round(max_score, 3),
                "candidate_chain_score": confidence,
                "analyst_summary": (
                    f"{len(group)} events form a possible entity-continuous temporal sequence over "
                    f"{int((last_seen - first_seen).total_seconds())} seconds. Analyst validation is required."
                ),
                "caution_note": CAUTION,
            }
        )
    summary = pd.DataFrame(summaries)
    if not summary.empty:
        summary = summary.sort_values(["candidate_chain_score", "event_count"], ascending=False).reset_index(drop=True)
    return membership.sort_values(["chain_id", "timestamp"]).reset_index(drop=True), summary


def build_event_event_graph_edges(links: pd.DataFrame) -> pd.DataFrame:
    if links.empty:
        return pd.DataFrame(columns=["source", "target", "edge_type", "weight", "time_delta_seconds", "evidence"])
    return pd.DataFrame(
        {
            "source": "event:" + links["source_event_id"].astype(str),
            "target": "event:" + links["target_event_id"].astype(str),
            "edge_type": "POSSIBLY_PRECEDES",
            "weight": links["link_score"],
            "time_delta_seconds": links["time_delta_seconds"],
            "evidence": links["link_reasons"],
        }
    )
