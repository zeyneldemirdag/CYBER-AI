from __future__ import annotations

from pathlib import Path

import pandas as pd

from .entity_resolution import (
    build_entity_key,
    normalize_event_type,
    normalize_host,
    normalize_ip,
    normalize_path,
    normalize_process,
    normalize_user,
    resolve_event_entities,
)
from .sequence_rules import matching_sequence_rules


CAUTION_NOTE = (
    "Correlation indicates shared telemetry context or behavioral similarity. It does not establish "
    "common actor identity or confirmed attack attribution."
)
CLUSTER_CAUTION = (
    "This cluster is an analyst triage construct, not confirmed incident attribution, APT detection, "
    "or proof of a common actor."
)


def _split_keys(value: object) -> list[str]:
    if value is None or pd.isna(value):
        return []
    if isinstance(value, list):
        return [str(item) for item in value]
    return [item for item in str(value).split("|") if item]


def _join(values: list[str]) -> str:
    return "|".join(sorted(set(value for value in values if value)))


def _infer_source(row: pd.Series) -> str:
    attack_type = str(row.get("attack_type", "") or "").lower()
    host = str(row.get("host", "") or "").lower()
    action = str(row.get("action", "") or "").lower()
    if attack_type in {"wordpress_probe", "sensitive_file_probe", "sql_injection_probe", "web_scan"}:
        return "nginx"
    if host.startswith("lab-web") and action in {"allowed", "blocked", "observed"}:
        return "nginx"
    if attack_type == "ssh_bruteforce_attempt" or host.startswith("lab-db") or host.startswith("lab-web"):
        return "linux_auth"
    if attack_type == "windows_failed_logon" or host.startswith("win-"):
        return "windows_security"
    return "unknown"


def _request_path(row: pd.Series) -> str:
    if "request_path" in row and pd.notna(row.get("request_path")):
        return normalize_path(row.get("request_path"))
    attack_type = str(row.get("attack_type", "") or "")
    mapping = {
        "wordpress_probe": "/wp-login-family",
        "sensitive_file_probe": "/sensitive-file-family",
        "sql_injection_probe": "/query-injection-family",
        "web_scan": "/scan-family",
    }
    return mapping.get(attack_type, "unknown_path")


def _process(row: pd.Series) -> str:
    if "process" in row and pd.notna(row.get("process")):
        return normalize_process(row.get("process"))
    attack_type = str(row.get("attack_type", "") or "")
    if attack_type == "ssh_bruteforce_attempt":
        return "sshd"
    if attack_type == "windows_failed_logon":
        return "windows_logon"
    return "unknown_process"


def _window(timestamp: pd.Timestamp, minutes: int) -> str:
    rounded = timestamp.floor(f"{minutes}min")
    return f"window_{minutes}m_{rounded.strftime('%Y%m%dT%H%M%S')}"


def build_correlation_event_table(
    clean_logs_path: str | Path,
    edge_table_path: str | Path | None = None,
    temporal_edges_path: str | Path | None = None,
) -> pd.DataFrame:
    clean_logs = pd.read_csv(clean_logs_path)
    if "source_log_id" not in clean_logs.columns:
        raise ValueError("clean logs must include source_log_id")
    clean_logs["timestamp"] = pd.to_datetime(clean_logs["timestamp"], errors="raise")

    rows = []
    for idx, row in clean_logs.sort_values("timestamp").reset_index(drop=True).iterrows():
        request_path = _request_path(row)
        process = _process(row)
        record = {
            "event_id": f"corr_event:{idx + 1:06d}",
            "source_log_id": row["source_log_id"],
            "timestamp": row["timestamp"],
            "telemetry_source": _infer_source(row),
            "src_ip": normalize_ip(row.get("src_ip")),
            "dst_ip": normalize_ip(row.get("dst_ip")),
            "user": normalize_user(row.get("user")),
            "host": normalize_host(row.get("host")),
            "request_path": request_path,
            "process": process,
            "event_type": normalize_event_type(row.get("event_type")),
            "action": normalize_event_type(row.get("action")),
            "label": normalize_event_type(row.get("label")),
            "attack_type": normalize_event_type(row.get("attack_type")),
        }
        entities = resolve_event_entities(record)
        record.update(
            {
                "entity_keys": _join(entities["entity_keys"]),
                "ip_entities": _join(entities["ip_entities"]),
                "user_entities": _join(entities["user_entities"]),
                "host_entities": _join(entities["host_entities"]),
                "path_entities": _join(entities["path_entities"]),
                "process_entities": _join(entities["process_entities"]),
                "window_5m": _window(row["timestamp"], 5),
                "window_15m": _window(row["timestamp"], 15),
                "window_30m": _window(row["timestamp"], 30),
                "window_60m": _window(row["timestamp"], 60),
            }
        )
        rows.append(record)
    return pd.DataFrame(rows)


def _intersection_score(values_a: object, values_b: object) -> float:
    set_a = set(_split_keys(values_a))
    set_b = set(_split_keys(values_b))
    if not set_a or not set_b:
        return 0.0
    return 100.0 if set_a.intersection(set_b) else 0.0


def _temporal_score(delta_seconds: float, max_window_minutes: int) -> float:
    max_seconds = max_window_minutes * 60
    if delta_seconds > max_seconds:
        return 0.0
    return max(0.0, 100.0 * (1.0 - (delta_seconds / max_seconds)))


def _attack_type_score(a: str, b: str) -> float:
    if a == "none" or b == "none":
        return 0.0
    if a == b:
        return 100.0
    a_family = a.split("_", 1)[0]
    b_family = b.split("_", 1)[0]
    return 60.0 if a_family == b_family else 0.0


def _level(score: float) -> str:
    if score >= 80:
        return "critical"
    if score >= 60:
        return "high"
    if score >= 30:
        return "medium"
    return "low"


def _reason_list(component_scores: dict[str, float], sequence_rules: list[dict]) -> str:
    reasons = []
    names = {
        "same_ip_score": "shared IP context",
        "same_user_score": "shared user context",
        "same_host_score": "shared host context",
        "same_path_family_score": "shared path family",
        "same_process_family_score": "shared process family",
        "temporal_proximity_score": "close temporal proximity",
        "attack_type_similarity_score": "similar attack type family",
        "cross_source_bonus": "cross-source telemetry evidence",
        "graph_relation_score": "shared graph relation context",
    }
    for key, label in names.items():
        if component_scores.get(key, 0) >= 50:
            reasons.append(label)
    for rule in sequence_rules:
        reasons.append(rule["description"])
    return "; ".join(reasons) if reasons else "weak contextual similarity"


def compute_pairwise_correlations(
    events_df: pd.DataFrame,
    max_window_minutes: int = 60,
    minimum_score: float = 30.0,
) -> pd.DataFrame:
    events = events_df.copy().sort_values("timestamp").reset_index(drop=True)
    events["timestamp"] = pd.to_datetime(events["timestamp"], errors="raise")
    rows = []
    for i in range(len(events)):
        event_a = events.iloc[i].to_dict()
        for j in range(i + 1, len(events)):
            event_b = events.iloc[j].to_dict()
            delta_seconds = (event_b["timestamp"] - event_a["timestamp"]).total_seconds()
            if delta_seconds > max_window_minutes * 60:
                break
            delta_minutes = delta_seconds / 60.0
            sequence_rules = matching_sequence_rules(event_a, event_b, delta_minutes)
            sequence_score = max([rule["score"] for rule in sequence_rules], default=0.0)
            same_ip_score = _intersection_score(event_a["ip_entities"], event_b["ip_entities"])
            same_user_score = _intersection_score(event_a["user_entities"], event_b["user_entities"])
            same_host_score = _intersection_score(event_a["host_entities"], event_b["host_entities"])
            same_path_family_score = _intersection_score(event_a["path_entities"], event_b["path_entities"])
            same_process_family_score = _intersection_score(event_a["process_entities"], event_b["process_entities"])
            temporal_proximity_score = _temporal_score(delta_seconds, max_window_minutes)
            attack_type_similarity_score = _attack_type_score(event_a["attack_type"], event_b["attack_type"])
            cross_source_bonus = 100.0 if event_a["telemetry_source"] != event_b["telemetry_source"] else 0.0
            graph_relation_score = 100.0 if same_host_score >= 100 or same_user_score >= 100 else 0.0
            component_scores = {
                "same_ip_score": same_ip_score,
                "same_user_score": same_user_score,
                "same_host_score": same_host_score,
                "same_path_family_score": same_path_family_score,
                "same_process_family_score": same_process_family_score,
                "temporal_proximity_score": temporal_proximity_score,
                "sequence_score": sequence_score,
                "attack_type_similarity_score": attack_type_similarity_score,
                "cross_source_bonus": cross_source_bonus,
                "graph_relation_score": graph_relation_score,
            }
            score = (
                0.18 * same_ip_score
                + 0.14 * same_user_score
                + 0.14 * same_host_score
                + 0.08 * same_path_family_score
                + 0.08 * same_process_family_score
                + 0.14 * temporal_proximity_score
                + 0.10 * sequence_score
                + 0.06 * attack_type_similarity_score
                + 0.04 * cross_source_bonus
                + 0.04 * graph_relation_score
            )
            score = max(0.0, min(100.0, round(score, 3)))
            if score < minimum_score:
                continue
            rows.append(
                {
                    "event_id_a": event_a["event_id"],
                    "event_id_b": event_b["event_id"],
                    "timestamp_a": event_a["timestamp"],
                    "timestamp_b": event_b["timestamp"],
                    "telemetry_source_a": event_a["telemetry_source"],
                    "telemetry_source_b": event_b["telemetry_source"],
                    "time_delta_seconds": int(delta_seconds),
                    "correlation_score": score,
                    "correlation_level": _level(score),
                    **component_scores,
                    "correlation_reasons": _reason_list(component_scores, sequence_rules),
                    "sequence_rule_ids": _join([rule["rule_id"] for rule in sequence_rules]),
                    "possible_mitre_tactics": _join([tactic for rule in sequence_rules for tactic in rule["possible_mitre_tactics"]]),
                    "caution_note": CAUTION_NOTE,
                }
            )
    return pd.DataFrame(rows)


class _UnionFind:
    def __init__(self, values: list[str]) -> None:
        self.parent = {value: value for value in values}

    def find(self, value: str) -> str:
        while self.parent[value] != value:
            self.parent[value] = self.parent[self.parent[value]]
            value = self.parent[value]
        return value

    def union(self, a: str, b: str) -> None:
        root_a = self.find(a)
        root_b = self.find(b)
        if root_a != root_b:
            self.parent[max(root_a, root_b)] = min(root_a, root_b)


def build_correlation_clusters(
    events_df: pd.DataFrame,
    correlations_df: pd.DataFrame,
    minimum_edge_score: float = 50.0,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    events = events_df.copy()
    uf = _UnionFind(events["event_id"].tolist())
    strong = correlations_df[correlations_df["correlation_score"] >= minimum_edge_score] if not correlations_df.empty else pd.DataFrame()
    for _, row in strong.iterrows():
        uf.union(row["event_id_a"], row["event_id_b"])

    root_to_cluster = {}
    cluster_ids = {}
    for event_id in events["event_id"]:
        root = uf.find(event_id)
        if root not in root_to_cluster:
            root_to_cluster[root] = f"cluster:{len(root_to_cluster) + 1:04d}"
        cluster_ids[event_id] = root_to_cluster[root]
    events["cluster_id"] = events["event_id"].map(cluster_ids)

    cluster_events = events[
        [
            "cluster_id",
            "event_id",
            "source_log_id",
            "timestamp",
            "telemetry_source",
            "event_type",
            "src_ip",
            "user",
            "host",
            "request_path",
            "process",
            "attack_type",
            "label",
        ]
    ].rename(columns={"label": "anomaly_or_label_context"})

    summaries = []
    for cluster_id, group in events.groupby("cluster_id"):
        event_ids = set(group["event_id"])
        edges = strong[strong["event_id_a"].isin(event_ids) & strong["event_id_b"].isin(event_ids)] if not strong.empty else pd.DataFrame()
        scores = edges["correlation_score"].tolist() if not edges.empty else [0.0]
        sequence_rules = []
        tactics = []
        if not edges.empty:
            for value in edges.get("sequence_rule_ids", []):
                sequence_rules.extend(_split_keys(value))
            for value in edges.get("possible_mitre_tactics", []):
                tactics.extend(_split_keys(value))
        source_count = group["telemetry_source"].nunique()
        risk = min(100.0, round((sum(scores) / len(scores)) * 0.55 + max(scores) * 0.25 + source_count * 5 + len(set(sequence_rules)) * 3, 3))
        first_seen = pd.to_datetime(group["timestamp"]).min()
        last_seen = pd.to_datetime(group["timestamp"]).max()
        summaries.append(
            {
                "cluster_id": cluster_id,
                "first_seen": first_seen,
                "last_seen": last_seen,
                "duration_seconds": int((last_seen - first_seen).total_seconds()),
                "event_count": len(group),
                "telemetry_sources": _join(group["telemetry_source"].tolist()),
                "involved_ips": _join(group["src_ip"].tolist()),
                "involved_users": _join(group["user"].tolist()),
                "involved_hosts": _join(group["host"].tolist()),
                "involved_paths": _join(group["request_path"].tolist()),
                "involved_processes": _join(group["process"].tolist()),
                "observed_event_types": _join(group["event_type"].tolist()),
                "possible_sequence_rules": _join(sequence_rules),
                "possible_mitre_tactics": _join(tactics),
                "average_pairwise_score": round(sum(scores) / len(scores), 3),
                "max_pairwise_score": round(max(scores), 3),
                "cluster_risk_score": risk,
                "cluster_level": _level(risk),
                "analyst_summary": _analyst_summary(group, first_seen, last_seen),
                "caution_note": CLUSTER_CAUTION,
            }
        )
    return cluster_events, pd.DataFrame(summaries).sort_values(["cluster_risk_score", "event_count"], ascending=False)


def _analyst_summary(group: pd.DataFrame, first_seen: pd.Timestamp, last_seen: pd.Timestamp) -> str:
    sources = _join(group["telemetry_source"].tolist())
    duration = int((last_seen - first_seen).total_seconds())
    event_types = _join(group["event_type"].tolist())
    return (
        f"Events from {sources} telemetry occurred within {duration} seconds and include {event_types} activity. "
        "This may represent related telemetry context and should be reviewed by an analyst."
    )


def generate_correlation_graph_tables(
    events_df: pd.DataFrame,
    correlations_df: pd.DataFrame,
    cluster_events_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    nodes = {}
    edges = []

    def add_node(node_id: str, node_type: str, raw_value: str) -> None:
        nodes[node_id] = {"node_id": node_id, "node_type": node_type, "raw_value": raw_value}

    for _, row in events_df.iterrows():
        event_node = f"event:{row['event_id']}"
        add_node(event_node, "Event", row["event_id"])
        for entity_type, column, edge_type, node_type in [
            ("ip", "src_ip", "EVENT_HAS_IP", "IP"),
            ("user", "user", "EVENT_HAS_USER", "User"),
            ("host", "host", "EVENT_OCCURRED_ON_HOST", "Host"),
            ("path", "request_path", "EVENT_REQUESTED_PATH", "Path"),
            ("process", "process", "EVENT_USED_PROCESS", "Process"),
        ]:
            value = row[column]
            if str(value).startswith("unknown_"):
                continue
            node_id = build_entity_key(entity_type, value)
            add_node(node_id, node_type, str(value))
            edges.append({"source": event_node, "target": node_id, "edge_type": edge_type, "weight": 1.0})

    for _, row in correlations_df.iterrows():
        edges.append(
            {
                "source": f"event:{row['event_id_a']}",
                "target": f"event:{row['event_id_b']}",
                "edge_type": "POSSIBLY_RELATED_TO",
                "weight": row["correlation_score"],
            }
        )

    for _, row in cluster_events_df.iterrows():
        cluster_node = f"cluster:{row['cluster_id']}"
        add_node(cluster_node, "CorrelationCluster", row["cluster_id"])
        edges.append(
            {
                "source": f"event:{row['event_id']}",
                "target": cluster_node,
                "edge_type": "EVENT_BELONGS_TO_CLUSTER",
                "weight": 1.0,
            }
        )

    node_df = pd.DataFrame(nodes.values(), columns=["node_id", "node_type", "raw_value"]).sort_values("node_id")
    edge_df = pd.DataFrame(edges, columns=["source", "target", "edge_type", "weight"])
    clusters_df = cluster_events_df[["cluster_id", "event_id", "source_log_id", "timestamp", "telemetry_source"]].copy()
    return node_df, edge_df, clusters_df
