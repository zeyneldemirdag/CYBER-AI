from __future__ import annotations

import pandas as pd

from .stage_taxonomy import STAGE_TAXONOMY


CAUTION_NOTE = "Candidate stage mapping is heuristic and requires analyst review; it is not confirmed ATT&CK activity."


def _stage(stage_id: str, score: float, evidence: str) -> dict:
    taxonomy = STAGE_TAXONOMY[stage_id]
    return {
        "candidate_stage": stage_id,
        "stage_score": float(score),
        "evidence": evidence,
        "possible_mitre_tactics": "|".join(taxonomy["possible_mitre_tactics"]),
        "caution_note": CAUTION_NOTE,
    }


def map_event_to_candidate_stages(event: pd.Series | dict) -> list[dict]:
    data = event.to_dict() if isinstance(event, pd.Series) else dict(event)
    event_type = str(data.get("event_type", "") or "").lower()
    attack_type = str(data.get("attack_type", "") or "").lower()
    action = str(data.get("action", "") or "").lower()
    telemetry_source = str(data.get("telemetry_source", "") or "").lower()
    request_path = str(data.get("request_path", "") or "").lower()
    process = str(data.get("process", "") or "").lower()
    user = str(data.get("user", "") or "").lower()

    stages = []
    web_probe_types = {"wordpress_probe", "sensitive_file_probe", "sql_injection_probe", "web_scan"}
    if telemetry_source == "nginx" and (attack_type in web_probe_types or "probe" in attack_type):
        stages.append(_stage("reconnaissance_like", 78, f"nginx web probe evidence: {attack_type} {request_path}".strip()))
        stages.append(_stage("initial_access_like", 58, f"suspicious web request evidence: {attack_type}"))
    if event_type == "failed_login":
        stages.append(_stage("credential_access_like", 82, f"failed login evidence from {telemetry_source}: {attack_type}"))
        stages.append(_stage("initial_access_like", 50, "suspicious authentication attempt evidence"))
    if event_type == "login" and action in {"success", "privilege_observed"}:
        stages.append(_stage("valid_account_or_access_like", 65, f"successful or privileged login context for user {user}"))
    if action == "privilege_observed" or "administrator" in user:
        stages.append(_stage("privilege_escalation_like", 62, f"privilege-related user/action context: {user} {action}"))
    if process not in {"", "unknown_process", "sshd", "windows_logon"}:
        stages.append(_stage("execution_like", 55, f"process evidence observed: {process}"))
    if event_type in {"login", "failed_login"} and telemetry_source in {"linux_auth", "windows_security"}:
        stages.append(_stage("lateral_movement_like", 42, f"remote authentication telemetry on host {data.get('host', '')}"))
    return stages


def map_cluster_events_to_stages(cluster_events_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, event in cluster_events_df.iterrows():
        for mapping in map_event_to_candidate_stages(event):
            rows.append(
                {
                    "cluster_id": event.get("cluster_id"),
                    "event_id": event.get("event_id"),
                    "source_log_id": event.get("source_log_id"),
                    "timestamp": event.get("timestamp"),
                    "telemetry_source": event.get("telemetry_source"),
                    "event_type": event.get("event_type"),
                    **mapping,
                }
            )
    return pd.DataFrame(
        rows,
        columns=[
            "cluster_id",
            "event_id",
            "source_log_id",
            "timestamp",
            "telemetry_source",
            "event_type",
            "candidate_stage",
            "stage_score",
            "evidence",
            "possible_mitre_tactics",
            "caution_note",
        ],
    )
