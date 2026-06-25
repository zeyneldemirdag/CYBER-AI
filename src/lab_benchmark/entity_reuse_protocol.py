from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ENTITY_POOLS = {
    "shared_user_pool": [f"shared_user_{idx}" for idx in range(8)],
    "shared_host_pool": [f"shared-host-{idx}" for idx in range(6)],
    "shared_src_ip_pool": [f"10.77.0.{20 + idx}" for idx in range(12)],
    "shared_process_pool": ["curl", "powershell.exe", "backup_agent", "scanner", "ssh"],
    "shared_domain_pool": ["updates.lab.local", "backup.lab.local", "health.lab.local", "cdn.lab.local"],
    "known_admin_entities": ["shared_user_0", "shared_user_1", "shared-host-0"],
    "known_scanner_entities": ["shared_user_2", "shared-host-1", "10.77.0.22"],
    "ambiguous_entities": ["shared_user_3", "shared-host-2", "10.77.0.23"],
}


def apply_entity_reuse_protocol(events: pd.DataFrame, protocol: str) -> tuple[pd.DataFrame, dict[str, object]]:
    transformed = events.copy().sort_values("timestamp").reset_index(drop=True)
    if protocol in {"shared_entity_chronological", "hard_negative_focus", "scenario_family_holdout"}:
        transformed = _shared_entities(transformed)
    elif protocol == "unseen_entity_test":
        transformed = _unseen_test_entities(transformed)
    elif protocol == "standard_chronological":
        pass
    else:
        transformed = _mixed_entities(transformed)
    report = build_entity_reuse_report(transformed, protocol)
    return transformed, report


def build_entity_reuse_report(events: pd.DataFrame, protocol: str, output_path: str | Path | None = None) -> dict[str, object]:
    label_sets = {}
    for label, group in events.groupby("label"):
        label_sets[label] = {
            "users": set(group["user"].astype(str)),
            "hosts": set(group["host"].astype(str)),
            "src_ips": set(group["src_ip"].astype(str)),
            "processes": set(group["process"].astype(str)),
        }
    normal = label_sets.get("normal", {})
    attack = label_sets.get("attack", {})
    shared_counts = {
        key: len(normal.get(key, set()) & attack.get(key, set()))
        for key in ["users", "hosts", "src_ips", "processes"]
    }
    split_sets = {}
    if "split" in events.columns:
        for split, group in events.groupby("split"):
            split_sets[split] = set(group["src_ip"].astype(str)) | set(group["user"].astype(str)) | set(group["host"].astype(str))
    unseen_test = len(split_sets.get("test", set()) - (split_sets.get("train", set()) | split_sets.get("validation", set())))
    report = {
        "protocol": protocol,
        "entity_overlap_train_validation_test": {key: len(value) for key, value in split_sets.items()},
        "normal_suspicious_shared_entity_counts": shared_counts,
        "unseen_test_entity_count": unseen_test,
        "expected_difficulty": {
            "standard_chronological": "medium",
            "shared_entity_chronological": "hard",
            "unseen_entity_test": "hardest",
            "hard_negative_focus": "hard",
            "scenario_family_holdout": "hard",
        }.get(protocol, "hard"),
    }
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def _shared_entities(events: pd.DataFrame) -> pd.DataFrame:
    for idx in events.index:
        events.at[idx, "user"] = ENTITY_POOLS["shared_user_pool"][idx % len(ENTITY_POOLS["shared_user_pool"])]
        events.at[idx, "host"] = ENTITY_POOLS["shared_host_pool"][idx % len(ENTITY_POOLS["shared_host_pool"])]
        events.at[idx, "src_ip"] = ENTITY_POOLS["shared_src_ip_pool"][idx % len(ENTITY_POOLS["shared_src_ip_pool"])]
        if events.at[idx, "process"]:
            events.at[idx, "process"] = ENTITY_POOLS["shared_process_pool"][idx % len(ENTITY_POOLS["shared_process_pool"])]
    return events


def _unseen_test_entities(events: pd.DataFrame) -> pd.DataFrame:
    cutoff = int(len(events) * 0.85)
    for idx in events.index[cutoff:]:
        events.at[idx, "user"] = f"unseen_user_{idx}"
        events.at[idx, "host"] = f"unseen-host-{idx}"
        events.at[idx, "src_ip"] = f"10.199.{idx % 20}.{idx % 250}"
    return events


def _mixed_entities(events: pd.DataFrame) -> pd.DataFrame:
    events = _shared_entities(events)
    return _unseen_test_entities(events)
