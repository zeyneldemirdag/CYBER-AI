import argparse
import json
from pathlib import Path


def generate_soc_quality_report(
    soc_output_dir: str | Path,
    mitre_output_dir: str | Path | None,
    output_path: str | Path,
) -> dict:
    soc_output_dir = Path(soc_output_dir)
    with (soc_output_dir / "prediction_output.json").open("r", encoding="utf-8") as prediction_file:
        alerts = json.load(prediction_file)
    with (soc_output_dir / "prediction_summary.json").open("r", encoding="utf-8") as summary_file:
        prediction_summary = json.load(summary_file)

    mitre_summary = _read_mitre_summary(mitre_output_dir)
    predicted_attack_count = int(prediction_summary.get("predicted_attack_count", 0))
    report = {
        "total_alerts": len(alerts),
        "predicted_attack_count": predicted_attack_count,
        "attack_type_available_count": _count_available(alerts, "attack_type", empty_values={"", "unknown"}),
        "event_type_available_count": _count_available(alerts, "event_type"),
        "signal_keywords_available_count": sum(1 for alert in alerts if alert.get("signal_keywords")),
        "reason_features_available_count": sum(1 for alert in alerts if alert.get("top_reason_features")),
        "explanation_available_count": _count_available(alerts, "explanation"),
        "mitre_mapped_count": int(mitre_summary.get("mapped_alerts", 0)) if mitre_summary else 0,
        "unknown_mapping_count": int((mitre_summary.get("technique_counts", {}) if mitre_summary else {}).get("unknown", 0)),
        "normal_alert_count": int(prediction_summary.get("predicted_normal_count", 0)),
        "average_risk_score": float(prediction_summary.get("average_risk_score", 0)),
        "risk_level_counts": prediction_summary.get("risk_level_counts", {}),
    }
    report["quality_score_0_100"] = _quality_score(report)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as output_file:
        json.dump(report, output_file, indent=2, sort_keys=True)
    return report


def _read_mitre_summary(mitre_output_dir: str | Path | None) -> dict | None:
    if mitre_output_dir is None:
        return None
    summary_path = Path(mitre_output_dir) / "mitre_summary.json"
    if not summary_path.exists():
        return None
    with summary_path.open("r", encoding="utf-8") as summary_file:
        return json.load(summary_file)


def _count_available(alerts: list[dict], field: str, empty_values: set[str] | None = None) -> int:
    empty_values = empty_values or {""}
    count = 0
    for alert in alerts:
        value = alert.get(field)
        if value is None:
            continue
        if str(value).strip().lower() in empty_values:
            continue
        count += 1
    return count


def _quality_score(report: dict) -> int:
    total_alerts = max(int(report["total_alerts"]), 1)
    score = 0
    if report["attack_type_available_count"] / total_alerts > 0.5:
        score += 20
    if report["event_type_available_count"] / total_alerts > 0.5:
        score += 20
    if report["signal_keywords_available_count"] / total_alerts > 0.5:
        score += 20
    if report["explanation_available_count"] / total_alerts > 0.9:
        score += 20
    if report["predicted_attack_count"] > 0 and report["mitre_mapped_count"] > 0:
        score += 20
    return max(0, min(100, score))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a quality report for SOC alert outputs.")
    parser.add_argument("--soc-dir", required=True, help="SOC output directory containing prediction_output.json.")
    parser.add_argument("--mitre-dir", default=None, help="Optional MITRE output directory containing mitre_summary.json.")
    parser.add_argument("--output", required=True, help="Path for quality report JSON.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    generate_soc_quality_report(args.soc_dir, args.mitre_dir, args.output)


if __name__ == "__main__":
    main()
