from pathlib import Path

from soc.soc_enrichment import enrich_soc_predictions


MITRE_RUNS = [
    {
        "model_source": "baseline_sample_graph_enriched",
        "input": Path("reports/soc_outputs/baseline_sample_graph_enriched/prediction_output.json"),
        "output_dir": Path("reports/soc_outputs/baseline_sample_graph_enriched_mitre"),
    },
    {
        "model_source": "baseline_cicids_graph_enriched",
        "input": Path("reports/soc_outputs/baseline_cicids_graph_enriched/prediction_output.json"),
        "output_dir": Path("reports/soc_outputs/baseline_cicids_graph_enriched_mitre"),
    },
    {
        "model_source": "static_graph_sample",
        "input": Path("reports/soc_outputs/static_graph_sample/prediction_output.json"),
        "output_dir": Path("reports/soc_outputs/static_graph_sample_mitre"),
    },
    {
        "model_source": "static_graph_cicids",
        "input": Path("reports/soc_outputs/static_graph_cicids/prediction_output.json"),
        "output_dir": Path("reports/soc_outputs/static_graph_cicids_mitre"),
    },
]


def run_sprint9_mitre_recommendations() -> list[dict]:
    summaries = []
    for mitre_run in MITRE_RUNS:
        if not mitre_run["input"].exists():
            print(f"Skipping {mitre_run['model_source']}: missing {mitre_run['input']}")
            continue
        summary = enrich_soc_predictions(mitre_run["input"], mitre_run["output_dir"], mitre_run["model_source"])
        summaries.append({**summary, "output_dir": str(mitre_run["output_dir"])})
    return summaries


def main() -> None:
    for summary in run_sprint9_mitre_recommendations():
        print(
            f"model_source={summary['model_source']}, total_alerts={summary['total_alerts']}, "
            f"mapped_alerts={summary['mapped_alerts']}, top_technique_counts={summary['technique_counts']}, "
            f"output_dir={summary['output_dir']}"
        )


if __name__ == "__main__":
    main()
