import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from dashboard_data import build_dashboard_summary, discover_soc_sources, load_soc_source


OUTPUT_DIR = Path("reports/dashboard_bundle")


def run_dashboard_export(output_dir: str | Path = OUTPUT_DIR) -> dict:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    sources = discover_soc_sources()
    dashboard_summary = build_dashboard_summary()

    _write_json(output_dir / "dashboard_summary.json", dashboard_summary)
    _write_json(output_dir / "available_sources.json", sources)

    all_alerts = []
    quality_rows = []
    technique_counts: dict[str, int] = {}

    for source in sources:
        source_name = source["source_name"]
        loaded = load_soc_source(source_name)
        source_summary = {
            "source_name": source_name,
            "prediction_summary": loaded["prediction_summary"],
            "mitre_summary": loaded["mitre_summary"],
            "quality_report": loaded["quality_report"],
        }
        _write_json(output_dir / f"source_{source_name}_summary.json", source_summary)

        for alert in loaded["mitre_enriched_alerts"] or loaded["prediction_output"]:
            all_alerts.append({"source_name": source_name, **alert})
        quality_rows.append(
            {
                "source_name": source_name,
                "quality_score_0_100": loaded["quality_report"].get("quality_score_0_100", 0),
            }
        )
        for technique_id, count in loaded["mitre_summary"].get("technique_counts", {}).items():
            technique_counts[str(technique_id)] = technique_counts.get(str(technique_id), 0) + int(count)

    alerts_df = pd.DataFrame(all_alerts)
    if alerts_df.empty:
        top_alerts = pd.DataFrame()
        high_risk_alerts = pd.DataFrame()
    else:
        top_alerts = alerts_df.sort_values("risk_score", ascending=False).head(25)
        high_risk_alerts = alerts_df[alerts_df["risk_level"].isin(["high", "critical"])]

    top_alerts.to_csv(output_dir / "top_alerts.csv", index=False)
    high_risk_alerts.to_csv(output_dir / "high_risk_alerts.csv", index=False)
    pd.DataFrame(
        [{"technique_id": key, "count": value} for key, value in sorted(technique_counts.items())]
    ).to_csv(output_dir / "mitre_technique_summary.csv", index=False)
    pd.DataFrame(quality_rows).to_csv(output_dir / "quality_summary.csv", index=False)

    return {
        "total_sources": dashboard_summary["total_sources"],
        "total_alerts": dashboard_summary["total_alerts"],
        "high_risk_alerts": int(len(high_risk_alerts)),
        "output_dir": str(output_dir),
    }


def _write_json(path: Path, value: object) -> None:
    with path.open("w", encoding="utf-8") as output_file:
        json.dump(value, output_file, indent=2, sort_keys=True)


def main() -> None:
    summary = run_dashboard_export()
    print(
        f"total_sources={summary['total_sources']}, total_alerts={summary['total_alerts']}, "
        f"high_risk_alerts={summary['high_risk_alerts']}, output_folder={summary['output_dir']}"
    )


if __name__ == "__main__":
    main()
