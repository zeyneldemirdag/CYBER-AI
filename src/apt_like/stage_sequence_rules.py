STAGE_SEQUENCE_RULES = [
    ("reconnaissance_like", "initial_access_like", 60, 65, "possible stage transition from probing to initial access-like evidence", "Reconnaissance->Initial Access"),
    ("reconnaissance_like", "credential_access_like", 60, 70, "possible stage transition from probing to credential access-like evidence", "Reconnaissance->Credential Access"),
    ("initial_access_like", "credential_access_like", 60, 65, "candidate sequence from initial access-like signal to credential access-like signal", "Initial Access->Credential Access"),
    ("credential_access_like", "valid_account_or_access_like", 60, 75, "candidate sequence from failed authentication to valid account/access-like event", "Credential Access->Initial Access"),
    ("valid_account_or_access_like", "execution_like", 90, 65, "possible stage transition from access to execution-like evidence", "Initial Access->Execution"),
    ("execution_like", "persistence_like", 120, 55, "possible stage transition from execution to persistence-like evidence", "Execution->Persistence"),
    ("execution_like", "privilege_escalation_like", 120, 60, "possible stage transition from execution to privilege escalation-like evidence", "Execution->Privilege Escalation"),
    ("valid_account_or_access_like", "lateral_movement_like", 120, 62, "possible stage transition from access to lateral movement-like evidence", "Initial Access->Lateral Movement"),
    ("execution_like", "discovery_like", 120, 55, "possible stage transition from execution to discovery-like evidence", "Execution->Discovery"),
    ("discovery_like", "lateral_movement_like", 120, 60, "possible stage transition from discovery to lateral movement-like evidence", "Discovery->Lateral Movement"),
    ("lateral_movement_like", "collection_like", 180, 55, "possible stage transition from lateral movement to collection-like evidence", "Lateral Movement->Collection"),
    ("collection_like", "exfiltration_like", 180, 55, "possible stage transition from collection to exfiltration-like evidence", "Collection->Exfiltration"),
    ("execution_like", "command_and_control_like", 180, 50, "possible stage transition from execution to command and control-like evidence", "Execution->Command and Control"),
]


def match_stage_transition(from_stage: str, to_stage: str, delta_minutes: float) -> dict | None:
    for rule_id, (source, target, max_minutes, score, description, tactic_transition) in enumerate(STAGE_SEQUENCE_RULES, start=1):
        if source == from_stage and target == to_stage and 0 <= delta_minutes <= max_minutes:
            return {
                "rule_id": f"stage_rule:{rule_id:03d}",
                "from_stage": source,
                "to_stage": target,
                "max_time_delta_minutes": max_minutes,
                "base_score": score,
                "description": f"{description}; requires analyst validation",
                "possible_mitre_tactic_transition": tactic_transition,
                "caution": "This is a possible stage transition, not proof of malicious progression.",
            }
    return None
