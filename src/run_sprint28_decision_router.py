from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from decision_layer.decision_router import route_predictions
from decision_layer.model_agreement import write_agreement_reports
from decision_layer.prediction_loader import load_model_predictions
from decision_layer.router_evaluation import CAUTION, evaluate_router
from decision_layer.soc_decision_cards import generate_soc_decision_cards


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports" / "decision_router"


def parse_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def run_sprint28(args: argparse.Namespace) -> dict[str, object]:
    if args.quick:
        args.calibration = "none"
        args.routing_mode = "both"
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    report_roots = [PROJECT_ROOT / item for item in parse_csv(args.report_roots)]
    predictions = load_model_predictions(report_roots, parse_csv(args.models))
    if predictions.empty:
        payload = {"status": "skipped", "reason": "missing_predictions", "report_roots": [str(path) for path in report_roots]}
        _write_json(output_dir / "skipped_missing_predictions.json", payload)
        print("predictions_loaded=0")
        print(f"output_dir={output_dir}")
        return payload
    predictions.to_csv(output_dir / "standardized_predictions.csv", index=False)
    routed = route_predictions(
        predictions,
        {"method": args.calibration, "output_dir": output_dir / "calibration"},
        {"routing_mode": args.routing_mode, "threshold": args.threshold},
    )
    routed.to_csv(output_dir / "routed_predictions.csv", index=False)
    write_agreement_reports(routed, output_dir)
    generate_soc_decision_cards(routed, output_dir)
    evaluation = evaluate_router(routed, output_dir)
    summary = {
        "predictions_loaded": int(len(predictions)),
        "experiments_loaded": sorted(predictions["experiment_source"].dropna().astype(str).unique().tolist()),
        "calibration_method": args.calibration,
        "routing_mode": args.routing_mode,
        **evaluation["summary"],
        "recommended_next_sprint": "Integrate decision cards into the read-only dashboard or validate routing on larger controlled and real SIEM export telemetry.",
        "caution": CAUTION,
    }
    _write_json(output_dir / "router_summary.json", summary)
    _write_json(output_dir / "limitations.json", {"not_production_ready": True, "not_apt_detection": True, "not_confirmed_compromise": True, "not_full_tgn_tgat": True, "caution": CAUTION})
    print(f"predictions_loaded={summary['predictions_loaded']}")
    print(f"experiments_loaded={summary['experiments_loaded']}")
    print(f"calibration_method={summary['calibration_method']}")
    print(f"routing_mode={summary['routing_mode']}")
    print(f"router_f1={summary['router_f1']}")
    print(f"best_single_model_f1={summary['best_single_model_f1']}")
    print(f"router_gain_over_best_single_f1={summary['router_gain_over_best_single_f1']}")
    print(f"high_confidence_precision={summary['high_confidence_precision']}")
    print(f"abstention_rate={summary['abstention_rate']}")
    print(f"final_interpretation={summary['final_interpretation']}")
    print(f"output_dir={output_dir}")
    return summary


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-28 model decision router.")
    parser.add_argument("--report-roots", default="reports/lab_benchmark_evaluation,reports/hard_negative_benchmark,reports/inductive_cold_start")
    parser.add_argument("--models", default="mlp,static_embedding,temporal_memory")
    parser.add_argument("--calibration", choices=["none", "temperature_scaling", "isotonic", "sigmoid", "sigmoid_platt_scaling"], default="none")
    parser.add_argument("--routing-mode", choices=["operational", "diagnostic", "both"], default="operational")
    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    return parser.parse_args()


def main() -> None:
    run_sprint28(parse_args())


if __name__ == "__main__":
    main()
