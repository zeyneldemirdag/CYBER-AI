import argparse
import json
from pathlib import Path

import pandas as pd


MODEL_PAIRS = {
    "logistic_regression": "static_logistic_regression",
    "random_forest": "static_random_forest",
}
METRICS = ["accuracy", "precision", "recall", "f1"]


def compare_static_graph_baseline(
    classical_dir: str | Path,
    static_graph_dir: str | Path,
    output_json: str | Path,
    output_csv: str | Path,
) -> dict[str, dict[str, float]]:
    classical_metrics = _read_metrics(Path(classical_dir))
    static_metrics = _read_metrics(Path(static_graph_dir))
    comparison = {}
    rows = []

    for classical_model, static_model in MODEL_PAIRS.items():
        model_family = classical_model
        comparison[model_family] = {}
        for metric in METRICS:
            classical_value = float(classical_metrics[classical_model][metric])
            static_value = float(static_metrics[static_model][metric])
            delta = static_value - classical_value
            comparison[model_family][f"classical_graph_enriched_{metric}"] = classical_value
            comparison[model_family][f"static_graph_{metric}"] = static_value
            comparison[model_family][f"delta_{metric}"] = delta
            rows.append(
                {
                    "model_family": model_family,
                    "metric": metric,
                    "classical_graph_enriched": classical_value,
                    "static_graph": static_value,
                    "delta": delta,
                }
            )

    output_json = Path(output_json)
    output_csv = Path(output_csv)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w", encoding="utf-8") as output_file:
        json.dump(comparison, output_file, indent=2, sort_keys=True)
    pd.DataFrame(rows).to_csv(output_csv, index=False)
    return comparison


def _read_metrics(report_dir: Path) -> dict[str, dict[str, object]]:
    with (report_dir / "metrics.json").open("r", encoding="utf-8") as metrics_file:
        return json.load(metrics_file)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare graph-enriched classical and static graph baselines.")
    parser.add_argument("--classical-dir", required=True)
    parser.add_argument("--static-graph-dir", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--output-csv", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    compare_static_graph_baseline(args.classical_dir, args.static_graph_dir, args.output_json, args.output_csv)


if __name__ == "__main__":
    main()
