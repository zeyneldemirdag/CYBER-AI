from __future__ import annotations

import random
from datetime import datetime, timedelta

import pandas as pd


FAMILIES = [
    "benign_scanner_vs_web_probe",
    "admin_maintenance_vs_suspicious_execution",
    "backup_activity_vs_data_collection",
    "normal_auth_noise_vs_bruteforce",
    "health_check_vs_beacon_like",
    "shared_identity_normal_and_suspicious",
]


def generate_hard_negative_events(scale: str = "tiny", seed: int = 42) -> pd.DataFrame:
    target_scenarios = {"tiny": 36, "small": 180, "medium": 600}.get(scale, 36)
    rng = random.Random(seed)
    base = datetime.fromisoformat("2026-06-13T10:00:00")
    rows: list[dict[str, object]] = []
    for idx in range(target_scenarios):
        family = FAMILIES[idx % len(FAMILIES)]
        is_benign = idx % 2 == 0
        scenario_id = f"hard_{scale}_{idx:05d}"
        scenario_type = f"{family}_{'benign' if is_benign else 'suspicious'}"
        start = base + timedelta(minutes=idx * 3)
        rows.extend(_scenario_events(scenario_id, scenario_type, family, is_benign, start, idx, rng))
    return pd.DataFrame(rows).sort_values("timestamp").reset_index(drop=True)


def _scenario_events(scenario_id: str, scenario_type: str, family: str, benign: bool, start: datetime, idx: int, rng: random.Random) -> list[dict[str, object]]:
    user = f"reuse_user_{idx % 10}"
    host = f"reuse-host-{idx % 8}"
    src_ip = f"10.88.{idx % 12}.{20 + idx % 200}"
    dst_ip = f"172.31.{idx % 8}.{40 + idx % 100}"
    entity_group = f"reuse_group_{idx % 6}"
    label = "normal" if benign else "attack"
    attack_type = "none" if benign else family
    templates = _templates(family, benign)
    rows = []
    for step, template in enumerate(templates):
        rows.append(
            {
                "timestamp": (start + timedelta(seconds=step * 35 + rng.randint(0, 5))).isoformat(timespec="seconds"),
                "telemetry_source": template["telemetry_source"],
                "src_ip": src_ip,
                "dst_ip": dst_ip,
                "user": user if template["event_type"] not in {"web_request", "web_probe", "dns_query"} else "unknown_user",
                "host": host,
                "event_type": template["event_type"],
                "action": template["action"],
                "request_path": template.get("request_path", ""),
                "process": template.get("process", ""),
                "domain": template.get("domain", ""),
                "label": label,
                "attack_type": attack_type,
                "scenario_id": scenario_id,
                "scenario_type": scenario_type,
                "difficulty_level": "hard",
                "hard_negative_family": family,
                "entity_reuse_group": entity_group,
                "stage_hint_for_evaluation_only": template["stage"],
                "explanation_for_evaluation_only": _explanation(family, benign),
            }
        )
    return rows


def _templates(family: str, benign: bool) -> list[dict[str, str]]:
    if family == "benign_scanner_vs_web_probe":
        path = "/admin" if not benign else "/health"
        return [
            {"telemetry_source": "nginx", "event_type": "web_probe" if not benign else "web_request", "action": "blocked" if not benign else "allowed", "request_path": path, "stage": "recon_like" if not benign else "benign_scanner"},
            {"telemetry_source": "firewall", "event_type": "connect", "action": "allowed", "stage": "network_activity"},
        ]
    if family == "admin_maintenance_vs_suspicious_execution":
        return [
            {"telemetry_source": "linux_auth", "event_type": "login" if benign else "failed_login", "action": "success" if benign else "failure", "stage": "auth"},
            {"telemetry_source": "process", "event_type": "process_start", "action": "allowed", "process": "backup_agent" if benign else "curl", "stage": "execution_like"},
            {"telemetry_source": "dns", "event_type": "dns_query", "action": "allowed", "domain": "updates.lab.local" if benign else "cdn-lab.example", "stage": "network_activity"},
        ]
    if family == "backup_activity_vs_data_collection":
        return [
            {"telemetry_source": "process", "event_type": "process_start", "action": "allowed", "process": "backup_agent" if benign else "archive_tool", "stage": "collection_like"},
            {"telemetry_source": "firewall", "event_type": "connect", "action": "allowed", "stage": "transfer_like"},
        ]
    if family == "normal_auth_noise_vs_bruteforce":
        return [
            {"telemetry_source": "linux_auth", "event_type": "failed_login", "action": "failure", "stage": "auth_noise" if benign else "credential_access_like"},
            {"telemetry_source": "linux_auth", "event_type": "failed_login", "action": "failure", "stage": "auth_noise" if benign else "credential_access_like"},
            {"telemetry_source": "linux_auth", "event_type": "login", "action": "success", "stage": "benign_success" if benign else "account_access_like"},
        ]
    if family == "health_check_vs_beacon_like":
        return [
            {"telemetry_source": "dns", "event_type": "dns_query", "action": "allowed", "domain": "health.lab.local" if benign else "random-cdn.example", "stage": "health_check" if benign else "beacon_like"},
            {"telemetry_source": "firewall", "event_type": "connect", "action": "allowed", "stage": "periodic_network"},
        ]
    return [
        {"telemetry_source": "windows_security", "event_type": "login", "action": "success", "stage": "shared_identity"},
        {"telemetry_source": "process", "event_type": "process_start", "action": "allowed", "process": "powershell.exe" if not benign else "service_restart", "stage": "execution_like"},
    ]


def _explanation(family: str, benign: bool) -> str:
    return f"{family} {'benign lookalike' if benign else 'suspicious lookalike'}; evaluation metadata only"
