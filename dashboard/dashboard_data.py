import json
from pathlib import Path

import pandas as pd


SOC_SOURCE_NAMES = [
    "baseline_sample_graph_enriched",
    "baseline_cicids_graph_enriched",
    "static_graph_sample",
    "static_graph_cicids",
]


def load_json(path: str | Path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as input_file:
        return json.load(input_file)


def load_csv(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def discover_soc_sources(base_dir: str | Path = "reports/soc_outputs") -> list[dict]:
    base_dir = Path(base_dir)
    sources = []
    for source_name in SOC_SOURCE_NAMES:
        source_dir = base_dir / source_name
        mitre_dir = base_dir / f"{source_name}_mitre"
        quality_path = base_dir / f"{source_name}_quality.json"
        available_files = {
            "prediction_output_json": (source_dir / "prediction_output.json").exists(),
            "prediction_output_csv": (source_dir / "prediction_output.csv").exists(),
            "prediction_summary_json": (source_dir / "prediction_summary.json").exists(),
            "mitre_dir": mitre_dir.exists(),
            "quality_json": quality_path.exists(),
        }
        if any(available_files.values()):
            sources.append(
                {
                    "source_name": source_name,
                    "source_dir": str(source_dir),
                    "mitre_dir": str(mitre_dir),
                    "quality_path": str(quality_path),
                    "available_files": available_files,
                }
            )
    return sources


def load_soc_source(source_name: str, base_dir: str | Path = "reports/soc_outputs") -> dict:
    base_dir = Path(base_dir)
    source_dir = base_dir / source_name
    mitre_dir = base_dir / f"{source_name}_mitre"
    quality_path = base_dir / f"{source_name}_quality.json"
    return {
        "source_name": source_name,
        "prediction_output": load_json(source_dir / "prediction_output.json", default=[]),
        "prediction_summary": load_json(source_dir / "prediction_summary.json", default={}),
        "mitre_enriched_alerts": load_json(mitre_dir / "mitre_enriched_alerts.json", default=[]),
        "recommendation_output": load_json(mitre_dir / "recommendation_output.json", default=[]),
        "mitre_summary": load_json(mitre_dir / "mitre_summary.json", default={}),
        "quality_report": load_json(quality_path, default={}),
        "available_files": {
            "prediction_output_json": (source_dir / "prediction_output.json").exists(),
            "prediction_output_csv": (source_dir / "prediction_output.csv").exists(),
            "prediction_summary_json": (source_dir / "prediction_summary.json").exists(),
            "mitre_enriched_alerts_json": (mitre_dir / "mitre_enriched_alerts.json").exists(),
            "recommendation_output_json": (mitre_dir / "recommendation_output.json").exists(),
            "mitre_summary_json": (mitre_dir / "mitre_summary.json").exists(),
            "quality_json": quality_path.exists(),
        },
    }


def build_dashboard_summary(base_dir: str | Path = "reports/soc_outputs") -> dict:
    sources = discover_soc_sources(base_dir)
    total_alerts = 0
    total_predicted_attacks = 0
    risk_level_counts_global: dict[str, int] = {}
    mitre_technique_counts_global: dict[str, int] = {}
    average_risk_by_source = {}
    quality_scores_by_source = {}

    for source in sources:
        loaded = load_soc_source(source["source_name"], base_dir)
        prediction_summary = loaded["prediction_summary"]
        mitre_summary = loaded["mitre_summary"]
        quality_report = loaded["quality_report"]
        total_alerts += int(prediction_summary.get("total_predictions", 0))
        total_predicted_attacks += int(prediction_summary.get("predicted_attack_count", 0))
        average_risk_by_source[source["source_name"]] = float(prediction_summary.get("average_risk_score", 0))
        quality_scores_by_source[source["source_name"]] = int(quality_report.get("quality_score_0_100", 0))
        _merge_counts(risk_level_counts_global, prediction_summary.get("risk_level_counts", {}))
        _merge_counts(mitre_technique_counts_global, mitre_summary.get("technique_counts", {}))

    return {
        "total_sources": len(sources),
        "total_alerts": total_alerts,
        "total_predicted_attacks": total_predicted_attacks,
        "average_risk_by_source": average_risk_by_source,
        "risk_level_counts_global": risk_level_counts_global,
        "mitre_technique_counts_global": mitre_technique_counts_global,
        "quality_scores_by_source": quality_scores_by_source,
    }


def _merge_counts(target: dict[str, int], source: dict) -> None:
    for key, value in source.items():
        target[str(key)] = target.get(str(key), 0) + int(value)
