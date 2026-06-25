from __future__ import annotations

import random
from datetime import datetime, timedelta

import pandas as pd

from .scenario_schema import Scenario


SCENARIO_COUNTS = {
    "normal_admin": 10,
    "normal_web": 10,
    "normal_backup": 5,
    "web_probe_to_auth_attempt": 8,
    "brute_force_then_success": 8,
    "web_probe_auth_process": 8,
    "lateral_movement_like": 4,
    "data_collection_like": 4,
    "benign_scanner": 5,
    "maintenance_activity": 5,
}


def generate_lab_scenarios(seed: int = 42, start_time: str = "2026-06-13T09:00:00") -> tuple[list[Scenario], pd.DataFrame]:
    rng = random.Random(seed)
    base = datetime.fromisoformat(start_time)
    scenarios: list[Scenario] = []
    events: list[dict[str, object]] = []
    scenario_index = 0
    for scenario_type, count in SCENARIO_COUNTS.items():
        for _ in range(count):
            scenario_index += 1
            scenario_id = f"lab_scenario_{scenario_index:04d}"
            scenario_start = base + timedelta(minutes=scenario_index * 7)
            label = _label_for_type(scenario_type)
            entities = _entities_for(scenario_index, rng)
            scenario_events = _events_for_scenario(scenario_id, scenario_type, scenario_start, entities, label, rng)
            scenarios.append(
                Scenario(
                    scenario_id=scenario_id,
                    scenario_type=scenario_type,
                    start_time=scenario_start.isoformat(timespec="seconds"),
                    duration_minutes=6,
                    entities=entities,
                    expected_stage_labels=sorted(set(event["stage_hint_for_evaluation_only"] for event in scenario_events)),
                    expected_event_count=len(scenario_events),
                    label=label,
                )
            )
            events.extend(scenario_events)
    frame = pd.DataFrame(events).sort_values("timestamp").reset_index(drop=True)
    return scenarios, frame


def _label_for_type(scenario_type: str) -> str:
    if scenario_type in {"normal_admin", "normal_web", "normal_backup", "benign_scanner", "maintenance_activity"}:
        return "normal"
    if scenario_type in {"web_probe_to_auth_attempt", "web_probe_auth_process"}:
        return "suspicious"
    return "attack_like"


def _entities_for(index: int, rng: random.Random) -> dict[str, object]:
    return {
        "src_ip": f"10.20.{index % 30}.{10 + index % 200}",
        "user": f"user{index % 12}",
        "linux_host": f"linux-{index % 6}",
        "windows_host": f"win-{index % 5}",
        "web_host": f"web-{index % 4}",
        "process_names": ["powershell.exe", "backup_agent", "curl", "nginx", "ssh"],
        "requested_paths": ["/", "/login", "/admin", "/wp-login.php", "/backup/status", "/api/v1/report"],
        "domains": [f"service{index % 5}.lab.local", "updates.lab.local"],
        "ambiguity_note": "VPN/proxy/NAT ambiguity possible" if rng.random() < 0.2 else "none",
    }


def _events_for_scenario(scenario_id: str, scenario_type: str, start: datetime, entities: dict[str, object], label: str, rng: random.Random) -> list[dict[str, object]]:
    templates = _templates_for_type(scenario_type)
    rows = []
    for offset, template in enumerate(templates):
        rows.append(
            {
                "timestamp": (start + timedelta(seconds=offset * 45 + rng.randint(0, 8))).isoformat(timespec="seconds"),
                "telemetry_source": template["telemetry_source"],
                "src_ip": entities["src_ip"],
                "dst_ip": f"172.16.{offset % 10}.{20 + offset}",
                "user": entities["user"] if template["event_type"] not in {"web_request", "dns_query"} else "unknown_user",
                "host": entities.get(template.get("host_key", "web_host"), entities["web_host"]),
                "event_type": template["event_type"],
                "action": template["action"],
                "request_path": template.get("request_path", ""),
                "process": template.get("process", ""),
                "domain": template.get("domain", ""),
                "label": "normal" if label == "normal" else "attack",
                "attack_type": "none" if label == "normal" else scenario_type,
                "scenario_id": scenario_id,
                "scenario_type": scenario_type,
                "stage_hint_for_evaluation_only": template["stage"],
                "evaluation_only_note": "scenario_id and stage_hint_for_evaluation_only must not be model features",
            }
        )
    return rows


def _templates_for_type(scenario_type: str) -> list[dict[str, str]]:
    normal = [
        {"telemetry_source": "nginx", "event_type": "web_request", "action": "allowed", "request_path": "/", "stage": "benign_web"},
        {"telemetry_source": "dns", "event_type": "dns_query", "action": "allowed", "domain": "service.lab.local", "stage": "benign_resolution"},
    ]
    mapping = {
        "normal_admin": normal + [{"telemetry_source": "linux_auth", "event_type": "login", "action": "success", "host_key": "linux_host", "stage": "benign_admin"}],
        "normal_web": normal,
        "normal_backup": [{"telemetry_source": "process", "event_type": "process_start", "action": "allowed", "process": "backup_agent", "host_key": "linux_host", "stage": "benign_backup"}],
        "benign_scanner": [{"telemetry_source": "firewall", "event_type": "connect", "action": "allowed", "stage": "benign_scanner"}, {"telemetry_source": "nginx", "event_type": "web_request", "action": "allowed", "request_path": "/health", "stage": "benign_scanner"}],
        "maintenance_activity": [{"telemetry_source": "windows_security", "event_type": "login", "action": "success", "host_key": "windows_host", "stage": "benign_maintenance"}],
        "web_probe_to_auth_attempt": [{"telemetry_source": "nginx", "event_type": "web_probe", "action": "blocked", "request_path": "/wp-login.php", "stage": "recon_like"}, {"telemetry_source": "linux_auth", "event_type": "failed_login", "action": "failure", "host_key": "linux_host", "stage": "credential_access_like"}],
        "brute_force_then_success": [{"telemetry_source": "linux_auth", "event_type": "failed_login", "action": "failure", "host_key": "linux_host", "stage": "credential_access_like"}, {"telemetry_source": "linux_auth", "event_type": "failed_login", "action": "failure", "host_key": "linux_host", "stage": "credential_access_like"}, {"telemetry_source": "linux_auth", "event_type": "login", "action": "success", "host_key": "linux_host", "stage": "account_access_like"}],
        "web_probe_auth_process": [{"telemetry_source": "nginx", "event_type": "web_probe", "action": "blocked", "request_path": "/admin", "stage": "recon_like"}, {"telemetry_source": "process", "event_type": "process_start", "action": "allowed", "process": "curl", "host_key": "web_host", "stage": "execution_like"}],
        "lateral_movement_like": [{"telemetry_source": "windows_security", "event_type": "login", "action": "success", "host_key": "windows_host", "stage": "lateral_movement_like"}, {"telemetry_source": "firewall", "event_type": "lateral_connection", "action": "allowed", "stage": "lateral_movement_like"}],
        "data_collection_like": [{"telemetry_source": "process", "event_type": "process_start", "action": "allowed", "process": "powershell.exe", "host_key": "windows_host", "stage": "collection_like"}, {"telemetry_source": "dns", "event_type": "dns_query", "action": "allowed", "domain": "archive.lab.local", "stage": "collection_like"}],
    }
    return mapping[scenario_type]
