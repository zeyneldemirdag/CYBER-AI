SEQUENCE_RULES = [
    {
        "rule_id": "web_probe_to_failed_login",
        "source_event_types": ["connect"],
        "target_event_types": ["failed_login"],
        "source_attack_types": ["wordpress_probe", "sensitive_file_probe", "sql_injection_probe", "web_scan"],
        "target_attack_types": ["ssh_bruteforce_attempt", "windows_failed_logon"],
        "max_time_delta_minutes": 15,
        "score": 80,
        "description": "possible sequence from web probing to authentication anomaly; requires analyst review",
        "possible_mitre_tactics": ["Reconnaissance", "Credential Access"],
    },
    {
        "rule_id": "failed_login_to_successful_login",
        "source_event_types": ["failed_login"],
        "target_event_types": ["login"],
        "source_attack_types": ["ssh_bruteforce_attempt", "windows_failed_logon"],
        "target_attack_types": ["none"],
        "max_time_delta_minutes": 20,
        "score": 70,
        "description": "candidate multi-stage correlation from failed login activity to successful login; requires analyst review",
        "possible_mitre_tactics": ["Credential Access", "Initial Access"],
    },
    {
        "rule_id": "linux_windows_same_user",
        "source_event_types": ["failed_login", "login"],
        "target_event_types": ["failed_login", "login"],
        "source_attack_types": ["ssh_bruteforce_attempt", "none"],
        "target_attack_types": ["windows_failed_logon", "none"],
        "max_time_delta_minutes": 30,
        "score": 60,
        "description": "possible same-user activity across Linux and Windows telemetry; requires analyst review",
        "possible_mitre_tactics": ["Credential Access", "Lateral Movement"],
    },
    {
        "rule_id": "login_to_privilege_related_event",
        "source_event_types": ["login"],
        "target_event_types": ["login"],
        "source_attack_types": ["none"],
        "target_attack_types": ["none"],
        "max_time_delta_minutes": 20,
        "score": 45,
        "description": "possible login activity followed by privilege-related event; requires analyst review",
        "possible_mitre_tactics": ["Privilege Escalation"],
    },
]


def matching_sequence_rules(event_a: dict, event_b: dict, delta_minutes: float) -> list[dict]:
    matches = []
    if delta_minutes < 0:
        return matches
    for rule in SEQUENCE_RULES:
        if delta_minutes > rule["max_time_delta_minutes"]:
            continue
        if event_a.get("event_type") not in rule["source_event_types"]:
            continue
        if event_b.get("event_type") not in rule["target_event_types"]:
            continue
        source_attack_types = rule.get("source_attack_types") or []
        target_attack_types = rule.get("target_attack_types") or []
        if source_attack_types and event_a.get("attack_type") not in source_attack_types:
            continue
        if target_attack_types and event_b.get("attack_type") not in target_attack_types:
            continue
        matches.append(rule)
    return matches
