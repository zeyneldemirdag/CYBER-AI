from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


CAUTION = "The decision router is a prototype analyst-support layer. It does not confirm compromise, actor identity, campaign activity, or APT behavior, and it is not production-ready."


def export_decision_router_dashboard_data(project_root: str | Path = ".") -> dict[str, object]:
    root = Path(project_root)
    source = root / "reports" / "decision_router"
    outdir = root / "web_demo" / "demo_data" / "decision_router"
    bundle = root / "reports" / "dashboard_bundle"
    outdir.mkdir(parents=True, exist_ok=True)
    bundle.mkdir(parents=True, exist_ok=True)
    required = source / "router_summary.json"
    if not required.exists():
        payload = {"status": "skipped", "reason": "missing_router_outputs", "caution": CAUTION}
        _write_json(outdir / "skipped_missing_router_outputs.json", payload)
        return {"router_data_exported": False, "skipped": True, "files": [str(outdir / "skipped_missing_router_outputs.json")]}

    summary = _read_json(required)
    evaluation = _safe_csv(source / "router_evaluation.csv")
    routed = _safe_csv(source / "routed_predictions.csv")
    agreement = _safe_csv(source / "model_agreement.csv")
    disagreement = _safe_csv(source / "model_disagreement_cases.csv")
    high = _safe_csv(source / "high_confidence_cases.csv")
    uncertain = _safe_csv(source / "uncertain_cases.csv")
    cards = _read_json(source / "soc_decision_cards.json", [])
    limitations = _read_json(source / "limitations.json", {"caution": CAUTION})

    exports: dict[str, object] = {
        "router_summary.json": summary,
        "router_metrics.json": _metrics_payload(summary, evaluation),
        "model_comparison.json": evaluation.to_dict("records"),
        "model_agreement_summary.json": _agreement_summary(agreement),
        "model_disagreement_cases.json": _top_records(disagreement, 50),
        "high_confidence_cases.json": _top_records(high, 50),
        "uncertain_cases.json": _top_records(uncertain, 50),
        "soc_decision_cards.json": cards,
        "routing_distribution.json": _value_counts(routed, "selected_signal"),
        "confidence_distribution.json": _value_counts(routed, "confidence_level"),
        "abstention_summary.json": _abstention_summary(routed, summary),
        "limitations.json": {**limitations, "caution": limitations.get("caution", CAUTION)},
    }
    written = []
    for filename, payload in exports.items():
        path = outdir / filename
        _write_json(path, payload)
        written.append(str(path))
    _write_json(bundle / "decision_router_summary.json", summary)
    _write_json(bundle / "decision_router_cards_sample.json", cards[:10] if isinstance(cards, list) else [])
    written.extend([str(bundle / "decision_router_summary.json"), str(bundle / "decision_router_cards_sample.json")])
    return {
        "router_data_exported": True,
        "skipped": False,
        "dashboard_data_dir": str(outdir),
        "cards_exported": len(cards) if isinstance(cards, list) else 0,
        "files": written,
        "caution": CAUTION,
    }


def _metrics_payload(summary: dict, evaluation: pd.DataFrame) -> dict[str, object]:
    return {
        "predictions_loaded": summary.get("predictions_loaded", 0),
        "router_f1": summary.get("router_f1"),
        "best_single_model_f1": summary.get("best_single_model_f1"),
        "router_gain_over_best_single_f1": summary.get("router_gain_over_best_single_f1"),
        "high_confidence_precision": summary.get("high_confidence_precision"),
        "abstention_rate": summary.get("abstention_rate"),
        "rows": evaluation.to_dict("records"),
        "caution": CAUTION,
    }


def _agreement_summary(frame: pd.DataFrame) -> dict[str, object]:
    if frame.empty:
        return {"total": 0, "all_agree": 0, "partial_disagreement": 0, "high_disagreement": 0, "uncertain_cases": 0}
    levels = frame.get("disagreement_level", pd.Series("", index=frame.index)).astype(str)
    return {
        "total": int(len(frame)),
        "all_agree": int(frame.get("all_models_agree", pd.Series(False, index=frame.index)).fillna(False).astype(bool).sum()),
        "partial_disagreement": int(levels.isin(["low", "medium"]).sum()),
        "high_disagreement": int(levels.eq("high").sum()),
        "uncertain_cases": int(frame.get("confidence_level", pd.Series("", index=frame.index)).astype(str).isin(["low", "uncertain"]).sum()),
        "by_level": _value_counts(frame, "disagreement_level"),
    }


def _abstention_summary(frame: pd.DataFrame, summary: dict) -> dict[str, object]:
    if frame.empty:
        return {"abstention_count": 0, "abstention_rate": summary.get("abstention_rate", 0)}
    selected = frame.get("selected_signal", pd.Series("", index=frame.index)).astype(str)
    return {
        "abstention_count": int(selected.eq("abstain_uncertain").sum()),
        "abstention_rate": summary.get("abstention_rate", float(selected.eq("abstain_uncertain").mean())),
        "analyst_review_required": int(frame.get("analyst_review_required", pd.Series(False, index=frame.index)).fillna(False).astype(bool).sum()),
        "caution": CAUTION,
    }


def _value_counts(frame: pd.DataFrame, column: str) -> dict[str, int]:
    if frame.empty or column not in frame:
        return {}
    return {str(key): int(value) for key, value in frame[column].fillna("unknown").astype(str).value_counts().to_dict().items()}


def _top_records(frame: pd.DataFrame, limit: int) -> list[dict[str, object]]:
    if frame.empty:
        return []
    sort_col = "routed_probability" if "routed_probability" in frame else frame.columns[0]
    return frame.sort_values(sort_col, ascending=False).head(limit).fillna("").to_dict("records")


def _safe_csv(path: Path) -> pd.DataFrame:
    if not path.exists() or path.stat().st_size == 0:
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def _read_json(path: Path, default=None):
    if not path.exists():
        return {} if default is None else default
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
