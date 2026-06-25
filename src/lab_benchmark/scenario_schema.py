from __future__ import annotations

from dataclasses import dataclass, field, asdict


SCENARIO_TYPES = {
    "normal_admin",
    "normal_web",
    "normal_backup",
    "web_probe_to_auth_attempt",
    "brute_force_then_success",
    "web_probe_auth_process",
    "lateral_movement_like",
    "data_collection_like",
    "benign_scanner",
    "maintenance_activity",
}
LABELS = {"normal", "suspicious", "attack_like"}


@dataclass
class Scenario:
    scenario_id: str
    scenario_type: str
    start_time: str
    duration_minutes: int
    entities: dict[str, object]
    expected_stage_labels: list[str] = field(default_factory=list)
    expected_event_count: int = 0
    label: str = "normal"
    caution: str = "Synthetic lab scenario; scenario_id and stage hints are evaluation metadata only."

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def validate_scenario(scenario: Scenario | dict) -> dict[str, object]:
    payload = scenario.to_dict() if isinstance(scenario, Scenario) else dict(scenario)
    required = ["scenario_id", "scenario_type", "start_time", "duration_minutes", "entities", "expected_event_count", "label", "caution"]
    missing = [field for field in required if field not in payload]
    errors = []
    if missing:
        errors.append(f"missing fields: {missing}")
    if payload.get("scenario_type") not in SCENARIO_TYPES:
        errors.append("unsupported scenario_type")
    if payload.get("label") not in LABELS:
        errors.append("unsupported label")
    if "scenario_id" in payload.get("entities", {}):
        errors.append("scenario_id must not be a model entity feature")
    return {"valid": not errors, "errors": errors, "evaluation_only_fields": ["scenario_id", "expected_stage_labels", "stage_hint_for_evaluation_only"]}
