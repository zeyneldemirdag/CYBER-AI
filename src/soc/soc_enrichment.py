import argparse
import json
from pathlib import Path

import pandas as pd

try:
    from soc.mitre_mapping import map_alert_to_mitre
    from soc.recommendation_engine import generate_recommendations
except ModuleNotFoundError:
    from mitre_mapping import map_alert_to_mitre
    from recommendation_engine import generate_recommendations


def enrich_soc_predictions(
    prediction_output_path: str | Path,
    output_dir: str | Path,
    model_source: str | None = None,
) -> dict:
    with Path(prediction_output_path).open("r", encoding="utf-8") as prediction_file:
        alerts = json.load(prediction_file)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    enriched_alerts = []
    recommendations = []
    for alert in alerts:
        mitre_mapping = map_alert_to_mitre(alert)
        recommendation = generate_recommendations(alert, mitre_mapping)
        enriched_alert = {**alert, **mitre_mapping, **recommendation}
        enriched_alerts.append(enriched_alert)
        recommendations.append(
            {
                "alert_id": alert.get("alert_id"),
                "source_log_id": alert.get("source_log_id"),
                "model_source": alert.get("model_source", model_source),
                **mitre_mapping,
                **recommendation,
            }
        )

    _write_json(output_dir / "mitre_enriched_alerts.json", enriched_alerts)
    _write_json(output_dir / "recommendation_output.json", recommendations)
    _write_csv(output_dir / "mitre_enriched_alerts.csv", enriched_alerts)
    _write_csv(output_dir / "recommendation_output.csv", recommendations)

    summary = _build_summary(enriched_alerts, model_source)
    _write_json(output_dir / "mitre_summary.json", summary)
    return summary


def _build_summary(enriched_alerts: list[dict], model_source: str | None) -> dict:
    mapped_alerts = [
        alert for alert in enriched_alerts if alert.get("mitre_technique_id") not in {"none", "unknown"}
    ]
    confidences = [float(alert.get("mitre_mapping_confidence", 0)) for alert in enriched_alerts]
    return {
        "total_alerts": len(enriched_alerts),
        "mapped_alerts": len(mapped_alerts),
        "unmapped_alerts": len(enriched_alerts) - len(mapped_alerts),
        "technique_counts": _counts(alert.get("mitre_technique_id", "unknown") for alert in enriched_alerts),
        "tactic_counts": _counts(alert.get("mitre_tactic", "unknown") for alert in enriched_alerts),
        "priority_counts": _counts(alert.get("priority", "low") for alert in enriched_alerts),
        "average_mitre_mapping_confidence": round(sum(confidences) / len(confidences), 3) if confidences else 0.0,
        "model_source": model_source or _infer_model_source(enriched_alerts),
    }


def _infer_model_source(enriched_alerts: list[dict]) -> str | None:
    for alert in enriched_alerts:
        if alert.get("model_source"):
            return alert["model_source"]
    return None


def _counts(values) -> dict[str, int]:
    counts = {}
    for value in values:
        key = str(value)
        counts[key] = counts.get(key, 0) + 1
    return counts


def _write_json(path: Path, value: object) -> None:
    with path.open("w", encoding="utf-8") as output_file:
        json.dump(value, output_file, indent=2, sort_keys=True)


def _write_csv(path: Path, records: list[dict]) -> None:
    csv_records = []
    for record in records:
        csv_records.append(
            {
                key: json.dumps(value) if isinstance(value, (list, dict)) else value
                for key, value in record.items()
            }
        )
    pd.DataFrame(csv_records).to_csv(path, index=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Enrich SOC prediction outputs with MITRE mapping and recommendations.")
    parser.add_argument("--input", required=True, help="Path to prediction_output.json.")
    parser.add_argument("--output-dir", required=True, help="Output directory for MITRE-enriched SOC files.")
    parser.add_argument("--model-source", default=None, help="Optional model source label for summary metadata.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    enrich_soc_predictions(args.input, args.output_dir, args.model_source)


if __name__ == "__main__":
    main()
