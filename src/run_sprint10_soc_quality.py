from pathlib import Path

from run_sprint8b_prediction_outputs import run_sprint8b_prediction_outputs
from run_sprint9_mitre_recommendations import run_sprint9_mitre_recommendations
from soc.quality_report import generate_soc_quality_report


QUALITY_RUNS = [
    {
        "model_source": "baseline_sample_graph_enriched",
        "soc_dir": Path("reports/soc_outputs/baseline_sample_graph_enriched"),
        "mitre_dir": Path("reports/soc_outputs/baseline_sample_graph_enriched_mitre"),
        "output": Path("reports/soc_outputs/baseline_sample_graph_enriched_quality.json"),
    },
    {
        "model_source": "baseline_cicids_graph_enriched",
        "soc_dir": Path("reports/soc_outputs/baseline_cicids_graph_enriched"),
        "mitre_dir": Path("reports/soc_outputs/baseline_cicids_graph_enriched_mitre"),
        "output": Path("reports/soc_outputs/baseline_cicids_graph_enriched_quality.json"),
    },
    {
        "model_source": "static_graph_sample",
        "soc_dir": Path("reports/soc_outputs/static_graph_sample"),
        "mitre_dir": Path("reports/soc_outputs/static_graph_sample_mitre"),
        "output": Path("reports/soc_outputs/static_graph_sample_quality.json"),
    },
    {
        "model_source": "static_graph_cicids",
        "soc_dir": Path("reports/soc_outputs/static_graph_cicids"),
        "mitre_dir": Path("reports/soc_outputs/static_graph_cicids_mitre"),
        "output": Path("reports/soc_outputs/static_graph_cicids_quality.json"),
    },
]


def run_sprint10_soc_quality() -> list[dict]:
    run_sprint8b_prediction_outputs()
    run_sprint9_mitre_recommendations()

    reports = []
    for quality_run in QUALITY_RUNS:
        if not (quality_run["soc_dir"] / "prediction_output.json").exists():
            print(f"Skipping {quality_run['model_source']}: missing SOC prediction output")
            continue
        report = generate_soc_quality_report(quality_run["soc_dir"], quality_run["mitre_dir"], quality_run["output"])
        reports.append({**report, "model_source": quality_run["model_source"], "output": str(quality_run["output"])})
    return reports


def main() -> None:
    for report in run_sprint10_soc_quality():
        print(
            f"model_source={report['model_source']}, total_alerts={report['total_alerts']}, "
            f"predicted_attacks={report['predicted_attack_count']}, mitre_mapped_count={report['mitre_mapped_count']}, "
            f"quality_score={report['quality_score_0_100']}, output={report['output']}"
        )


if __name__ == "__main__":
    main()
