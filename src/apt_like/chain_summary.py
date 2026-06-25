from __future__ import annotations

import pandas as pd


CAUTION = (
    "APT-like candidate chains are analyst triage constructs. They do not establish APT activity, "
    "campaign attribution, common actor identity, or confirmed compromise."
)


DEFAULT_MISSING_EVIDENCE = [
    "no endpoint execution evidence",
    "no persistence evidence",
    "no second host activity",
    "no outbound C2-like behavior",
    "no data access evidence",
    "no exfiltration evidence",
    "no real attribution evidence",
]


DEFAULT_ALTERNATIVES = [
    "unrelated administrative activity",
    "user typo followed by valid login",
    "automated health check",
    "benign vulnerability scanner",
    "synthetic lab event coincidence",
    "shared NAT/VPN/proxy IP",
    "normal IT maintenance",
]


RECOMMENDED_CHECKS = [
    "validate source IP ownership and NAT/VPN context",
    "inspect authentication logs around the time window",
    "inspect Windows process parent-child relationships",
    "verify whether the login was expected",
    "inspect endpoint/EDR telemetry",
    "check DNS/proxy/firewall logs",
    "confirm whether lab activity was authorized",
]


def missing_evidence_for_stages(stages: set[str], host_count: int) -> list[str]:
    missing = []
    if "execution_like" not in stages:
        missing.append("no endpoint execution evidence")
    if "persistence_like" not in stages:
        missing.append("no persistence evidence")
    if "lateral_movement_like" not in stages or host_count < 2:
        missing.append("no second host activity")
    if "command_and_control_like" not in stages:
        missing.append("no outbound C2-like behavior")
    if "collection_like" not in stages:
        missing.append("no data access evidence")
    if "exfiltration_like" not in stages:
        missing.append("no exfiltration evidence")
    missing.append("no real attribution evidence")
    return missing


def alternative_explanations_for_chain() -> list[str]:
    return list(DEFAULT_ALTERNATIVES)


def generate_analyst_timeline(chain_rows: pd.DataFrame, missing_evidence: list[str], alternatives: list[str]) -> dict[str, str]:
    ordered = chain_rows.sort_values("timestamp")
    first = pd.to_datetime(ordered["timestamp"]).min()
    last = pd.to_datetime(ordered["timestamp"]).max()
    duration = int((last - first).total_seconds())
    sources = "|".join(sorted(ordered["telemetry_source"].dropna().unique()))
    stages = " -> ".join(ordered.drop_duplicates("candidate_stage")["candidate_stage"].tolist())
    strongest = ordered.sort_values("stage_score", ascending=False).iloc[0]
    weakest = ordered.sort_values("stage_score", ascending=True).iloc[0]
    concise = (
        f"Within {duration} seconds, events across {sources} telemetry formed a candidate multi-stage behavior "
        f"sequence: {stages}. The available evidence does not establish a common actor, confirmed intrusion, or APT campaign."
    )
    return {
        "concise_timeline": concise,
        "why_events_may_be_related": "Events are grouped through Sprint-22 correlation context, temporal proximity, and candidate stage transitions.",
        "strongest_evidence": f"{strongest['candidate_stage']} from {strongest['telemetry_source']} ({strongest['evidence']})",
        "weakest_evidence": f"{weakest['candidate_stage']} from {weakest['telemetry_source']} ({weakest['evidence']})",
        "missing_evidence": "; ".join(missing_evidence),
        "alternative_explanations": "; ".join(alternatives),
        "recommended_analyst_checks": "; ".join(RECOMMENDED_CHECKS),
        "caution": CAUTION,
    }


def generate_apt_like_summary(
    cluster_events_df: pd.DataFrame,
    event_stage_df: pd.DataFrame,
    chain_events_df: pd.DataFrame,
    chain_summary_df: pd.DataFrame,
) -> dict:
    def pipe_counts(column: str, output_name: str) -> list[dict[str, object]]:
        counts = {}
        if chain_summary_df.empty or column not in chain_summary_df.columns:
            return []
        for value in chain_summary_df[column].dropna():
            for item in str(value).split("|"):
                if not item:
                    continue
                counts[item] = counts.get(item, 0) + 1
        return [{output_name: key, "count": value} for key, value in sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:10]]

    return {
        "total_clusters_evaluated": int(cluster_events_df["cluster_id"].nunique()) if not cluster_events_df.empty else 0,
        "total_events_evaluated": int(cluster_events_df["event_id"].nunique()) if not cluster_events_df.empty else 0,
        "total_event_stage_mappings": int(len(event_stage_df)),
        "total_candidate_chains": int(len(chain_summary_df)),
        "multi_source_chain_count": int(chain_summary_df["telemetry_sources"].apply(lambda value: len(str(value).split("|")) > 1).sum()) if not chain_summary_df.empty else 0,
        "high_or_critical_chain_count": int(chain_summary_df["chain_level"].isin(["high", "critical"]).sum()) if not chain_summary_df.empty else 0,
        "chain_level_distribution": chain_summary_df["chain_level"].value_counts().to_dict() if not chain_summary_df.empty else {},
        "stage_distribution": event_stage_df["candidate_stage"].value_counts().to_dict() if not event_stage_df.empty else {},
        "top_stage_transitions": pipe_counts("stage_transition_rules", "stage_transition"),
        "top_missing_evidence": pipe_counts("missing_evidence", "missing_evidence"),
        "top_alternative_explanations": pipe_counts("alternative_explanation", "alternative_explanation"),
        "caution": CAUTION,
    }
