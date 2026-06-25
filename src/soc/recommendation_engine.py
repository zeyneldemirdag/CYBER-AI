DEFAULT_RECOMMENDATIONS = {
    "recommended_actions": [
        "Triage alert manually.",
        "Review linked log event.",
        "Escalate if risk level is high or critical.",
    ],
    "investigation_steps": [
        "Review related user, host, and IP timeline.",
        "Correlate with authentication and network logs.",
    ],
    "containment_suggestions": [
        "Apply containment according to policy if suspicious activity is confirmed.",
    ],
    "evidence_to_collect": [
        "Related log event",
        "User, host, and IP timeline",
        "Relevant network flow records",
    ],
}

RECOMMENDATIONS_BY_TECHNIQUE = {
    "T1110": {
        "recommended_actions": [
            "Review authentication logs for repeated failures.",
            "Enforce password reset for affected account if suspicious activity is confirmed.",
            "Check MFA status for affected account.",
            "Consider temporary account lockout according to policy.",
        ],
        "investigation_steps": [
            "Identify source IPs with repeated failed attempts.",
            "Check whether a successful login followed repeated failures.",
            "Compare login time and location with normal user behavior.",
        ],
        "containment_suggestions": [
            "Rate-limit or block suspicious source IPs according to policy.",
            "Temporarily disable affected account if risk is high or critical.",
        ],
        "evidence_to_collect": [
            "Authentication logs",
            "Source IP history",
            "User account timeline",
            "MFA events",
        ],
    },
    "T1078": {
        "recommended_actions": [
            "Review successful login context.",
            "Check unusual login time, host, source IP, or geolocation.",
            "Verify whether account credentials may be compromised.",
        ],
        "investigation_steps": [
            "Compare account activity with normal user behavior.",
            "Review recent password and MFA events.",
            "Inspect sessions created after the login.",
        ],
        "containment_suggestions": [
            "Force session revocation if suspicious activity is confirmed.",
            "Require credential reset according to policy.",
        ],
        "evidence_to_collect": [
            "Authentication logs",
            "Session records",
            "Account change history",
            "Host access logs",
        ],
    },
    "T1021": {
        "recommended_actions": [
            "Inspect source and destination hosts.",
            "Check remote service logs.",
            "Review recent successful logins before lateral connection.",
        ],
        "investigation_steps": [
            "Validate whether the remote connection is expected.",
            "Review host event logs around the connection time.",
            "Check for related account activity across hosts.",
        ],
        "containment_suggestions": [
            "Isolate destination host if risk is high or critical.",
            "Restrict remote service access according to policy.",
        ],
        "evidence_to_collect": [
            "Host event logs",
            "Remote service logs",
            "Network flow records",
            "User login timeline",
        ],
    },
    "T1046": {
        "recommended_actions": [
            "Review network flow records.",
            "Identify scanned ports and destination range.",
            "Check whether scan came from internal or external source.",
        ],
        "investigation_steps": [
            "Determine whether scanning behavior is authorized.",
            "Review source host process and network activity.",
        ],
        "containment_suggestions": [
            "Apply network segmentation or firewall review if needed.",
            "Restrict suspicious scanning source according to policy.",
        ],
        "evidence_to_collect": [
            "Network flow records",
            "Firewall logs",
            "Source host telemetry",
        ],
    },
    "T1498": {
        "recommended_actions": [
            "Check traffic volume and destination service availability.",
            "Review firewall/load balancer logs.",
            "Apply rate limiting or upstream mitigation according to policy.",
        ],
        "investigation_steps": [
            "Identify traffic sources and affected services.",
            "Compare traffic volume to baseline.",
        ],
        "containment_suggestions": [
            "Coordinate upstream mitigation according to incident policy.",
            "Temporarily rate-limit suspicious traffic if appropriate.",
        ],
        "evidence_to_collect": [
            "Firewall logs",
            "Load balancer logs",
            "Traffic volume metrics",
            "Service availability records",
        ],
    },
    "T1041": {
        "recommended_actions": [
            "Review outbound traffic volume and destination.",
            "Check sensitive data access logs.",
            "Preserve proxy/DNS/network flow evidence.",
        ],
        "investigation_steps": [
            "Identify data sources accessed before outbound transfer.",
            "Review destination reputation and business context.",
        ],
        "containment_suggestions": [
            "Consider host isolation if risk is high or critical.",
            "Restrict suspicious outbound destination according to policy.",
        ],
        "evidence_to_collect": [
            "Proxy logs",
            "DNS logs",
            "Network flow records",
            "Sensitive data access logs",
        ],
    },
}


def generate_recommendations(alert: dict, mitre_mapping: dict) -> dict:
    risk_level = str(alert.get("risk_level", "low")).lower()
    priority = risk_level if risk_level in {"low", "medium", "high", "critical"} else "low"
    technique_id = mitre_mapping.get("mitre_technique_id", "unknown")
    template = RECOMMENDATIONS_BY_TECHNIQUE.get(technique_id, DEFAULT_RECOMMENDATIONS)

    return {
        "priority": priority,
        "recommended_actions": template["recommended_actions"],
        "investigation_steps": template["investigation_steps"],
        "containment_suggestions": template["containment_suggestions"],
        "evidence_to_collect": template["evidence_to_collect"],
        "analyst_note": (
            f"Alert is mapped as possible technique {technique_id}. Recommendations are defensive, "
            "policy-aware, and should be validated by an analyst before action."
        ),
    }
