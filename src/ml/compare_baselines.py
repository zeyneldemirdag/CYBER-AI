import argparse
import json
from pathlib import Path

import pandas as pd


METRICS = ["accuracy", "precision", "recall", "f1"]


def compare_baselines(
    baseline_dir: str | Path,
    graph_dir: str | Path,
    output: str | Path,
) -> dict[str, dict[str, float]]:
    baseline_metrics = _read_metrics(Path(baseline_dir))
    graph_metrics = _read_metrics(Path(graph_dir))
    comparison = {}
    rows = []

    for model_name in sorted(set(baseline_metrics) & set(graph_metrics)):
        comparison[model_name] = {}
        for metric in METRICS:
            baseline_value = float(baseline_metrics[model_name][metric])
            graph_value = float(graph_metrics[model_name][metric])
            delta = graph_value - baseline_value
            comparison[model_name][f"baseline_{metric}"] = baseline_value
            comparison[model_name][f"graph_enriched_{metric}"] = graph_value
            comparison[model_name][f"delta_{metric}"] = delta
            rows.append(
                {
                    "model": model_name,
                    "metric": metric,
                    "baseline": baseline_value,
                    "graph_enriched": graph_value,
                    "delta": delta,
                }
            )

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as output_file:
        json.dump(comparison, output_file, indent=2, sort_keys=True)

    csv_output = output.with_suffix(".csv")
    pd.DataFrame(rows).to_csv(csv_output, index=False)
    return comparison


def _read_metrics(report_dir: Path) -> dict[str, dict[str, object]]:
    with (report_dir / "metrics.json").open("r", encoding="utf-8") as metrics_file:
        return json.load(metrics_file)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare basic and graph-enriched baseline report metrics.")
    parser.add_argument("--baseline-dir", required=True, help="Directory containing baseline metrics.json.")
    parser.add_argument("--graph-dir", required=True, help="Directory containing graph-enriched metrics.json.")
    parser.add_argument("--output", required=True, help="Path for comparison JSON. A CSV is written beside it.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    compare_baselines(args.baseline_dir, args.graph_dir, args.output)


if __name__ == "__main__":
    main()
