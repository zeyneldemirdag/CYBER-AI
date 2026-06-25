MITRE_MAPPINGS = [
    {
        "keywords": ["brute_force", "failed_login", "login_failure", "password"],
        "tactic": "Credential Access",
        "technique_id": "T1110",
        "technique_name": "Brute Force",
    },
    {
        "keywords": ["successful_login_after_failures", "suspicious_login", "login"],
        "tactic": "Defense Evasion / Persistence / Privilege Escalation / Initial Access",
        "technique_id": "T1078",
        "technique_name": "Valid Accounts",
    },
    {
        "keywords": ["lateral_connection", "lateral_after_login", "remote_connection"],
        "tactic": "Lateral Movement",
        "technique_id": "T1021",
        "technique_name": "Remote Services",
    },
    {
        "keywords": ["exfiltration", "data_transfer", "outbound"],
        "tactic": "Exfiltration",
        "technique_id": "T1041",
        "technique_name": "Exfiltration Over C2 Channel",
    },
    {
        "keywords": ["portscan", "port_scan", "scan", "network_scan"],
        "tactic": "Discovery",
        "technique_id": "T1046",
        "technique_name": "Network Service Discovery",
    },
    {
        "keywords": ["dos", "ddos", "dos_hulk"],
        "tactic": "Impact",
        "technique_id": "T1498",
        "technique_name": "Network Denial of Service",
    },
    {
        "keywords": ["bot", "botnet"],
        "tactic": "Command and Control",
        "technique_id": "T1105",
        "technique_name": "Ingress Tool Transfer",
    },
]
UNKNOWN_MAPPING = {
    "mitre_tactic": "Unknown / Needs Triage",
    "mitre_technique_id": "unknown",
    "mitre_technique_name": "Unknown technique",
    "mitre_mapping_confidence": 0.3,
    "mitre_mapping_reason": "possible MITRE mapping fallback because no deterministic keyword matched",
}
NORMAL_MAPPING = {
    "mitre_tactic": "None",
    "mitre_technique_id": "none",
    "mitre_technique_name": "No attack mapping",
    "mitre_mapping_confidence": 0.0,
    "mitre_mapping_reason": "alert predicted as normal",
}


def map_alert_to_mitre(alert: dict) -> dict:
    if str(alert.get("predicted_binary", "")).strip() == "0" or str(alert.get("predicted_label", "")).lower() == "normal":
        return NORMAL_MAPPING.copy()

    attack_type = str(alert.get("attack_type", "")).lower()
    mapping = _match_text(attack_type)
    if mapping:
        return _format_mapping(mapping, 0.95, f"possible MITRE mapping from attack_type keyword: {attack_type}")

    signal_keywords = _signal_keyword_text(alert.get("signal_keywords", []))
    mapping = _match_text(signal_keywords)
    if mapping:
        return _format_mapping(mapping, 0.85, "possible MITRE mapping from signal keywords")

    event_and_edge_text = f"{alert.get('event_type', '')} {alert.get('edge_types_joined', '')}".lower()
    mapping = _match_text(event_and_edge_text)
    if mapping:
        return _format_mapping(mapping, 0.8, "possible MITRE mapping from event or edge type signal")

    reason_text = _reason_feature_text(alert.get("top_reason_features", []))
    mapping = _match_text(reason_text)
    if mapping:
        return _format_mapping(mapping, 0.75, "possible MITRE mapping from reason feature text")

    explanation = str(alert.get("explanation", "")).lower()
    mapping = _match_text(explanation)
    if mapping:
        return _format_mapping(mapping, 0.6, "possible MITRE mapping from alert explanation text")

    return UNKNOWN_MAPPING.copy()


def _match_text(text: str) -> dict | None:
    normalized = str(text).lower()
    for mapping in MITRE_MAPPINGS:
        if any(keyword in normalized for keyword in mapping["keywords"]):
            return mapping
    return None


def _format_mapping(mapping: dict, confidence: float, reason: str) -> dict:
    return {
        "mitre_tactic": mapping["tactic"],
        "mitre_technique_id": mapping["technique_id"],
        "mitre_technique_name": mapping["technique_name"],
        "mitre_mapping_confidence": confidence,
        "mitre_mapping_reason": reason,
    }


def _reason_feature_text(reason_features) -> str:
    if not isinstance(reason_features, list):
        return str(reason_features).lower()

    parts = []
    for reason in reason_features:
        if isinstance(reason, dict):
            parts.extend([str(reason.get("feature", "")), str(reason.get("reason", ""))])
        else:
            parts.append(str(reason))
    return " ".join(parts).lower()


def _signal_keyword_text(signal_keywords) -> str:
    if isinstance(signal_keywords, list):
        return " ".join(str(keyword) for keyword in signal_keywords).lower()
    return str(signal_keywords).lower()
