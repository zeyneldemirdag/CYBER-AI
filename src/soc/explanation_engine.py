def generate_reason_features(row: dict, max_reasons: int = 5) -> list[dict]:
    reasons = []

    _add_reason(reasons, row, "probability", lambda value: float(value) >= 0.8, "model assigned high attack probability")
    _add_reason(reasons, row, "event_type", lambda value: str(value).lower() == "failed_login", "failed login event is present")
    _add_reason(
        reasons,
        row,
        "event_type",
        lambda value: str(value).lower() in {"login", "successful_login"}
        and (
            float(row.get("prior_failed_logins_same_user_5m", 0) or 0) > 0
            or float(row.get("prior_failed_logins_same_src_ip_5m", 0) or 0) > 0
        ),
        "login activity followed recent failures",
    )
    _add_reason(
        reasons,
        row,
        "edge_types_joined",
        lambda value: "failed_login" in str(value).lower(),
        "graph edges include failed-login behavior",
    )
    _add_reason(
        reasons,
        row,
        "edge_types_joined",
        lambda value: "lateral_connection" in str(value).lower(),
        "graph edges include lateral movement-like connection",
    )
    _add_reason(
        reasons,
        row,
        "signal_keywords",
        lambda value: _signal_contains(value, {"portscan", "port_scan"}),
        "alert contains port scan signal",
    )
    _add_reason(
        reasons,
        row,
        "signal_keywords",
        lambda value: _signal_contains(value, {"dos", "ddos", "dos_hulk"}),
        "alert contains denial-of-service signal",
    )
    _add_reason(
        reasons,
        row,
        "signal_keywords",
        lambda value: _signal_contains(value, {"bot"}),
        "alert contains bot-related signal",
    )
    _add_reason(
        reasons,
        row,
        "risk_level",
        lambda value: str(value).lower() in {"high", "critical"},
        "risk level is elevated",
    )
    _add_reason(
        reasons,
        row,
        "prior_failed_logins_same_user_5m",
        lambda value: float(value) > 0,
        "same user had recent failed logins",
    )
    _add_reason(
        reasons,
        row,
        "prior_failed_logins_same_src_ip_5m",
        lambda value: float(value) > 0,
        "same source IP had recent failed logins",
    )
    _add_reason(
        reasons,
        row,
        "successful_login_after_failures_5m",
        lambda value: int(float(value)) == 1,
        "successful login followed recent failures",
    )
    _add_reason(
        reasons,
        row,
        "lateral_after_login_10m",
        lambda value: int(float(value)) == 1,
        "lateral connection followed recent login",
    )
    _add_reason(
        reasons,
        row,
        "entity_edge_count",
        lambda value: float(value) >= 3,
        "many entity-to-entity graph links are associated with this event",
    )
    _add_reason(
        reasons,
        row,
        "unique_edge_types",
        lambda value: float(value) >= 3,
        "multiple graph edge types are involved",
    )
    _add_reason(
        reasons,
        row,
        "edge_count",
        lambda value: float(value) >= 4,
        "graph neighborhood contains multiple related edges",
    )
    _add_reason(
        reasons,
        row,
        "unique_source_nodes",
        lambda value: float(value) >= 2,
        "multiple source-side graph nodes are involved",
    )
    _add_reason(
        reasons,
        row,
        "unique_target_nodes",
        lambda value: float(value) >= 2,
        "multiple target-side graph nodes are involved",
    )

    if not reasons:
        return [{"feature": "none", "value": None, "reason": "no dominant reason feature available"}]
    return reasons[:max_reasons]


def generate_human_explanation(prediction_record: dict) -> str:
    source_log_id = prediction_record.get("source_log_id", "unknown event")
    predicted_label = prediction_record.get("predicted_label", "unknown")
    risk_level = prediction_record.get("risk_level", "unknown")
    signal_keywords = prediction_record.get("signal_keywords") or []
    signal_text = f" with signal {signal_keywords[0]}" if isinstance(signal_keywords, list) and signal_keywords else ""
    reasons = prediction_record.get("top_reason_features") or generate_reason_features(prediction_record)
    reason_texts = [reason["reason"] for reason in reasons if reason.get("reason") != "no dominant reason feature available"]

    if reason_texts:
        reason_clause = " and ".join(reason_texts[:2])
        return (
            f"Event {source_log_id} was flagged as {predicted_label}{signal_text} with {risk_level} risk. "
            f"This may indicate suspicious activity because {reason_clause}; analyst review is required."
        )
    return (
        f"Event {source_log_id} was flagged as {predicted_label}{signal_text} with {risk_level} risk, but no dominant "
        "reason feature was available; analyst review is required."
    )


def _add_reason(reasons: list[dict], row: dict, feature: str, predicate, reason: str) -> None:
    if feature not in row:
        return
    value = row.get(feature)
    try:
        if predicate(value):
            reasons.append({"feature": feature, "value": value, "reason": reason})
    except (TypeError, ValueError):
        return


def _signal_contains(value: object, keywords: set[str]) -> bool:
    if isinstance(value, list):
        values = {str(item).lower() for item in value}
    else:
        values = {item.strip().lower() for item in str(value).replace("|", ",").split(",")}
    return bool(values.intersection(keywords))
