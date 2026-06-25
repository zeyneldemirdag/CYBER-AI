SEVERITY_BY_ATTACK_TYPE = {
    "none": 0.1,
    "normal": 0.1,
    "brute_force": 0.7,
    "credential_access": 0.75,
    "dos": 0.65,
    "dos_hulk": 0.65,
    "ddos": 0.8,
    "bot": 0.6,
    "portscan": 0.5,
    "lateral_connection": 0.85,
    "lateral_movement": 0.9,
    "unknown_attack": 0.5,
}


def compute_risk_score(
    probability: float,
    predicted_label: str | int,
    attack_type: str | None = None,
    confidence: float | None = None,
    severity: float | None = None,
    chain_signal: float | None = None,
) -> float:
    probability = _clamp(float(probability), 0.0, 1.0)
    predicted_attack = str(predicted_label).strip().lower() in {"1", "attack", "malicious", "suspicious"}
    confidence = compute_confidence_score(probability) if confidence is None else _clamp(float(confidence), 0.0, 1.0)
    severity = _severity_for_attack_type(attack_type) if severity is None else _clamp(float(severity), 0.0, 1.0)
    chain_signal = 0.0 if chain_signal is None else _clamp(float(chain_signal), 0.0, 1.0)

    risk = probability * 100
    if not predicted_attack:
        risk = min(risk, 30 if probability < 0.9 else 45)
    else:
        risk += severity * 10

    risk += confidence * 10
    risk += chain_signal * 15
    return round(_clamp(risk, 0.0, 100.0), 3)


def risk_level_from_score(score: float) -> str:
    score = float(score)
    if score <= 30:
        return "low"
    if score <= 60:
        return "medium"
    if score <= 80:
        return "high"
    return "critical"


def compute_confidence_score(probability: float) -> float:
    probability = _clamp(float(probability), 0.0, 1.0)
    return round(max(probability, 1 - probability), 6)


def _severity_for_attack_type(attack_type: str | None) -> float:
    if attack_type is None:
        return 0.5
    normalized = str(attack_type).strip().lower()
    return SEVERITY_BY_ATTACK_TYPE.get(normalized, 0.55 if normalized and normalized != "none" else 0.1)


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))
