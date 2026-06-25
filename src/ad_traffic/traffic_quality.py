from __future__ import annotations

from collections import defaultdict, deque
from datetime import timedelta

import pandas as pd

from .schema import (
    OPTIONAL_CLICK_COLUMNS,
    REQUIRED_CLICK_COLUMNS,
    completeness_score,
    known,
    normalize_text,
    parse_boolean,
    validate_click_schema,
)


AUTOMATION_USER_AGENT_TOKENS = ("bot", "crawler", "spider", "headless", "selenium", "playwright", "curl/", "python-requests")
ENTITY_WEIGHTS = {"click_id": 30.0, "device_id": 30.0, "session_id": 25.0, "source_ip": 20.0}


def prepare_click_events(frame: pd.DataFrame) -> pd.DataFrame:
    validate_click_schema(frame)
    prepared = frame.copy()
    prepared["timestamp"] = pd.to_datetime(prepared["timestamp"], utc=True, errors="coerce")
    if prepared["timestamp"].isna().any():
        raise ValueError("Advertising click input contains invalid timestamps")

    fallback_by_column = {
        "click_id": "unknown_click",
        "campaign_id": "unknown_campaign",
        "source_ip": "unknown_ip",
        "session_id": "unknown_session",
        "device_id": "unknown_device",
        "request_path": "unknown_path",
        "challenge_outcome": "not_requested",
    }
    for column, fallback in fallback_by_column.items():
        prepared[column] = prepared[column].map(lambda value: normalize_text(value, fallback))
    for column in OPTIONAL_CLICK_COLUMNS:
        if column not in prepared.columns:
            prepared[column] = "unknown"
        prepared[column] = prepared[column].map(lambda value: normalize_text(value, "unknown"))
    prepared["conversion"] = prepared["conversion"].map(parse_boolean)
    prepared = prepared.sort_values("timestamp", kind="stable").reset_index(drop=True)
    prepared.insert(0, "event_id", [f"ad_click:{index:06d}" for index in range(1, len(prepared) + 1)])
    prepared["data_completeness_score"] = prepared.apply(
        completeness_score,
        axis=1,
        fields=["click_id", "campaign_id", "source_ip", "session_id", "device_id", "user_agent"],
    )
    return prepared


def _trim(queue: deque[pd.Timestamp], timestamp: pd.Timestamp, minutes: int) -> None:
    cutoff = timestamp - timedelta(minutes=minutes)
    while queue and queue[0] < cutoff:
        queue.popleft()


def _risk_level(score: float) -> str:
    if score >= 80:
        return "critical"
    if score >= 60:
        return "high"
    if score >= 35:
        return "medium"
    return "low"


def _recommendation(score: float, completeness: float) -> str:
    if completeness < 50:
        return "instrumentation_required"
    if score >= 80:
        return "analyst_review_and_temporary_restriction_candidate"
    if score >= 60:
        return "challenge_recommended"
    if score >= 35:
        return "monitor_and_validate_conversion"
    return "routine_monitoring"


def score_click_events(prepared: pd.DataFrame) -> pd.DataFrame:
    events = prepared.sort_values("timestamp", kind="stable").reset_index(drop=True).copy()
    source_windows: dict[str, deque[pd.Timestamp]] = defaultdict(deque)
    device_windows: dict[str, deque[pd.Timestamp]] = defaultdict(deque)
    session_windows: dict[str, deque[pd.Timestamp]] = defaultdict(deque)
    device_ips: dict[str, set[str]] = defaultdict(set)
    click_seen: dict[str, int] = defaultdict(int)
    source_history: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    device_history: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    output_rows: list[dict[str, object]] = []

    for row in events.to_dict("records"):
        timestamp = row["timestamp"]
        source = row["source_ip"]
        device = row["device_id"]
        session = row["session_id"]
        click_id = row["click_id"]
        for queue, minutes in ((source_windows[source], 10), (device_windows[device], 30), (session_windows[session], 10)):
            _trim(queue, timestamp, minutes)
            queue.append(timestamp)

        if known(source) and known(device):
            device_ips[device].add(source)
        click_reuse = click_seen[click_id] if known(click_id) else 0
        device_ip_count = len(device_ips[device]) if known(device) else 0
        source_prior_clicks, source_prior_conversions = source_history[source]
        device_prior_clicks, device_prior_conversions = device_history[device]
        prior_clicks = max(source_prior_clicks, device_prior_clicks)
        prior_conversions = max(source_prior_conversions, device_prior_conversions)
        prior_conversion_rate = prior_conversions / prior_clicks if prior_clicks else 0.0

        source_burst = min(25.0, max(0, len(source_windows[source]) - 3) * 5.0)
        device_burst = min(20.0, max(0, len(device_windows[device]) - 4) * 4.0)
        session_burst = min(15.0, max(0, len(session_windows[session]) - 3) * 3.0)
        click_reuse_score = 25.0 if click_reuse else 0.0
        device_rotation = min(15.0, max(0, device_ip_count - 2) * 5.0)
        user_agent = str(row.get("user_agent", "unknown")).lower()
        automation_score = 15.0 if any(token in user_agent for token in AUTOMATION_USER_AGENT_TOKENS) else 0.0
        challenge = str(row.get("challenge_outcome", "not_requested")).lower()
        challenge_score = 20.0 if challenge in {"failed", "timeout", "error"} else 0.0
        low_conversion_score = 10.0 if prior_clicks >= 5 and prior_conversion_rate == 0 else 0.0

        score = sum(
            (
                source_burst,
                device_burst,
                session_burst,
                click_reuse_score,
                device_rotation,
                automation_score,
                challenge_score,
                low_conversion_score,
            )
        )
        if row["conversion"]:
            score -= 25.0
        if challenge == "passed":
            score -= 10.0
        score = round(max(0.0, min(100.0, score)), 3)

        reason_features = []
        for name, value in (
            ("source_10m_burst", source_burst),
            ("device_30m_burst", device_burst),
            ("session_10m_burst", session_burst),
            ("reused_click_id", click_reuse_score),
            ("multi_ip_device", device_rotation),
            ("automation_user_agent", automation_score),
            ("challenge_failure", challenge_score),
            ("low_prior_conversion", low_conversion_score),
        ):
            if value > 0:
                reason_features.append(name)
        if row["conversion"]:
            reason_features.append("observed_conversion_reduced_risk")
        if challenge == "passed":
            reason_features.append("passed_challenge_reduced_risk")
        if not reason_features:
            reason_features.append("no_elevated_behavioral_signal")

        enriched = dict(row)
        enriched.update(
            {
                "source_clicks_10m": len(source_windows[source]),
                "device_clicks_30m": len(device_windows[device]),
                "session_clicks_10m": len(session_windows[session]),
                "click_id_prior_reuse_count": click_reuse,
                "device_unique_ip_count": device_ip_count,
                "prior_conversion_rate": round(prior_conversion_rate, 4),
                "traffic_quality_score": score,
                "traffic_quality_level": _risk_level(score),
                "reason_features": "|".join(reason_features),
                "recommended_action": _recommendation(score, float(row["data_completeness_score"])),
                "automatic_action_performed": False,
                "confirmed_invalid_click": False,
            }
        )
        output_rows.append(enriched)

        if known(click_id):
            click_seen[click_id] += 1
        source_history[source][0] += 1
        device_history[device][0] += 1
        if row["conversion"]:
            source_history[source][1] += 1
            device_history[device][1] += 1

    return pd.DataFrame(output_rows)


class _UnionFind:
    def __init__(self, values: list[str]) -> None:
        self.parent = {value: value for value in values}

    def find(self, value: str) -> str:
        while self.parent[value] != value:
            self.parent[value] = self.parent[self.parent[value]]
            value = self.parent[value]
        return value

    def union(self, left: str, right: str) -> None:
        left_root = self.find(left)
        right_root = self.find(right)
        if left_root != right_root:
            self.parent[right_root] = left_root


def build_click_chains(scored: pd.DataFrame, max_window_minutes: int = 30) -> tuple[pd.DataFrame, pd.DataFrame]:
    ordered = scored.sort_values("timestamp", kind="stable").reset_index(drop=True)
    row_by_id = {str(row["event_id"]): row for row in ordered.to_dict("records")}
    recent_by_entity: dict[tuple[str, str], deque[tuple[pd.Timestamp, str]]] = defaultdict(deque)
    links: list[dict[str, object]] = []
    union_find = _UnionFind(ordered["event_id"].astype(str).tolist())

    for row in ordered.to_dict("records"):
        timestamp = row["timestamp"]
        current_id = row["event_id"]
        candidate_entities: dict[str, list[str]] = defaultdict(list)
        for entity_type in ENTITY_WEIGHTS:
            value = str(row.get(entity_type, "unknown"))
            if not known(value):
                continue
            key = (entity_type, value)
            queue = recent_by_entity[key]
            cutoff = timestamp - timedelta(minutes=max_window_minutes)
            while queue and queue[0][0] < cutoff:
                queue.popleft()
            for previous_timestamp, previous_id in queue:
                candidate_entities[previous_id].append(entity_type)
            queue.append((timestamp, current_id))

        for previous_id, entity_types in candidate_entities.items():
            previous = row_by_id[previous_id]
            delta_seconds = max(0.0, (timestamp - previous["timestamp"]).total_seconds())
            temporal_score = max(0.0, 25.0 * (1.0 - delta_seconds / (max_window_minutes * 60.0)))
            entity_score = min(60.0, sum(ENTITY_WEIGHTS[entity_type] for entity_type in set(entity_types)))
            link_score = round(min(100.0, temporal_score + entity_score), 3)
            if link_score < 40:
                continue
            union_find.union(previous_id, current_id)
            links.append(
                {
                    "source_event_id": previous_id,
                    "target_event_id": current_id,
                    "source_timestamp": previous["timestamp"],
                    "target_timestamp": timestamp,
                    "time_delta_seconds": round(delta_seconds, 3),
                    "shared_entity_types": "|".join(sorted(set(entity_types))),
                    "link_score": link_score,
                    "relationship": "POSSIBLY_RELATED_AD_CLICK",
                    "caution_note": "Candidate traffic-quality relationship; not confirmed click fraud.",
                }
            )

    groups: dict[str, list[str]] = defaultdict(list)
    linked_ids = {item["source_event_id"] for item in links} | {item["target_event_id"] for item in links}
    for event_id in linked_ids:
        groups[union_find.find(event_id)].append(event_id)

    chain_rows = []
    for index, event_ids in enumerate(sorted(groups.values(), key=lambda values: min(values)), start=1):
        chain_events = ordered[ordered["event_id"].isin(event_ids)].sort_values("timestamp")
        chain_links = [item for item in links if item["source_event_id"] in event_ids and item["target_event_id"] in event_ids]
        first_seen = chain_events["timestamp"].min()
        last_seen = chain_events["timestamp"].max()
        shared_types = sorted({part for item in chain_links for part in item["shared_entity_types"].split("|") if part})
        chain_rows.append(
            {
                "chain_id": f"ad_chain:{index:05d}",
                "first_seen": first_seen,
                "last_seen": last_seen,
                "duration_seconds": round((last_seen - first_seen).total_seconds(), 3),
                "event_count": int(len(chain_events)),
                "link_count": int(len(chain_links)),
                "shared_entity_types": "|".join(shared_types),
                "max_traffic_quality_score": round(float(chain_events["traffic_quality_score"].max()), 3),
                "high_or_critical_events": int(chain_events["traffic_quality_level"].isin(["high", "critical"]).sum()),
                "analyst_note": "Candidate repeated advertising traffic sequence; human validation required.",
            }
        )
    return pd.DataFrame(links), pd.DataFrame(chain_rows)


def summarize_click_quality(scored: pd.DataFrame, links: pd.DataFrame, chains: pd.DataFrame) -> dict[str, object]:
    risk_distribution = {str(key): int(value) for key, value in scored["traffic_quality_level"].value_counts().items()}
    action_distribution = {str(key): int(value) for key, value in scored["recommended_action"].value_counts().items()}
    known_clicks = scored["click_id"].map(known)
    return {
        "total_events": int(len(scored)),
        "known_click_id_events": int(known_clicks.sum()),
        "unique_known_click_ids": int(scored.loc[known_clicks, "click_id"].nunique()),
        "unique_sources": int(scored.loc[scored["source_ip"].map(known), "source_ip"].nunique()),
        "unique_devices": int(scored.loc[scored["device_id"].map(known), "device_id"].nunique()),
        "observed_conversions": int(scored["conversion"].sum()),
        "observed_conversion_rate": round(float(scored["conversion"].mean()) if len(scored) else 0.0, 4),
        "average_traffic_quality_score": round(float(scored["traffic_quality_score"].mean()) if len(scored) else 0.0, 3),
        "high_or_critical_events": int(scored["traffic_quality_level"].isin(["high", "critical"]).sum()),
        "risk_distribution": risk_distribution,
        "recommended_action_distribution": action_distribution,
        "temporal_click_links": int(len(links)),
        "candidate_click_chains": int(len(chains)),
        "largest_candidate_chain": int(chains["event_count"].max()) if not chains.empty else 0,
        "automatic_blocking_performed": False,
        "confirmed_click_fraud": False,
        "billing_prevention_guaranteed": False,
        "positioning": "Post-click graph-temporal traffic quality decision support in shadow mode.",
        "caution": "Scores and chains are review signals, not confirmed invalid-click determinations or billing decisions.",
    }
