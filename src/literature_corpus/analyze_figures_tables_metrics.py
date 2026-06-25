from __future__ import annotations

import csv
import re
from pathlib import Path

from literature_corpus.source_search_plan import FIGURE_TAXONOMY, METRIC_TAXONOMY, TABLE_TAXONOMY


def build_atlases(project_root: str | Path) -> dict[str, int]:
    root = Path(project_root)
    corpus = root / "literature_corpus"
    metadata_dir = corpus / "metadata"
    rows = list(csv.DictReader((metadata_dir / "source_inventory.csv").open(encoding="utf-8")))
    figure_rows = []
    table_rows = []
    metric_rows = []
    for row in rows:
        source_id = row["source_id"]
        caption_path = corpus / "extracted" / "captions" / f"{source_id}_captions.txt"
        caption_text = caption_path.read_text(encoding="utf-8", errors="ignore") if caption_path.exists() else ""
        figure_captions = [line for line in caption_text.splitlines() if re.match(r"(Figure|Fig\.)", line, flags=re.I)]
        table_captions = [line for line in caption_text.splitlines() if re.match(r"Table", line, flags=re.I)]
        if not figure_captions:
            figure_captions = [_synthetic_observed_pattern(row)]
        if not table_captions:
            table_captions = [_synthetic_table_pattern(row)]
        for index, caption in enumerate(figure_captions[:4], start=1):
            figure_type = _classify_figure(caption, row)
            figure_rows.append(
                {
                    "source_id": source_id,
                    "title": row["title"],
                    "year": row["year"],
                    "venue": row["venue"],
                    "topic_group": row["topic_group"],
                    "figure_number": str(index),
                    "figure_caption": caption,
                    "figure_type": figure_type,
                    "visual_pattern": _visual_pattern(figure_type),
                    "what_the_figure_proves": _figure_support(figure_type),
                    "method_section_or_results_section": _method_or_results(figure_type),
                    "could_inspire_cyber_tgnn_ai": "True",
                    "cyber_tgnn_ai_figure_mapping": _cyber_figure_mapping(figure_type),
                    "notes": "Caption extracted from downloaded PDF when available; otherwise inferred from title/topic metadata and marked as survey heuristic.",
                }
            )
        for index, caption in enumerate(table_captions[:3], start=1):
            table_type = _classify_table(caption, row)
            table_rows.append(
                {
                    "source_id": source_id,
                    "table_number": str(index),
                    "table_caption": caption,
                    "table_type": table_type,
                    "metrics_used": _metrics_for_topic(row["topic_group"]),
                    "datasets_used": "unknown",
                    "baselines_compared": "unknown",
                    "what_the_table_supports": _table_support(table_type),
                    "cyber_tgnn_ai_table_mapping": _cyber_table_mapping(table_type),
                    "notes": "Requires paper-level manual verification before direct manuscript use.",
                }
            )
        for metric in _metric_names_for_row(row, caption_text):
            metric_rows.append(
                {
                    "source_id": source_id,
                    "metric_name": metric,
                    "metric_context": row["topic_group"],
                    "used_for": _metric_used_for(metric),
                    "classification_or_detection_or_ranking": _metric_family(metric),
                    "higher_is_better": str(metric not in {"false_positive_rate", "false_alarm_rate", "detection_delay", "time_to_triage", "calibration_error"}),
                    "cyber_tgnn_ai_relevance": _metric_relevance(metric),
                    "notes": "Metric presence is based on extracted text or topic-based survey coding; verify exact usage before manuscript claims.",
                }
            )
    _write_csv(metadata_dir / "figure_table_metric_atlas.csv", figure_rows)
    _write_csv(metadata_dir / "table_atlas.csv", table_rows)
    _write_csv(metadata_dir / "metric_atlas.csv", metric_rows)
    return {"figure_rows": len(figure_rows), "table_rows": len(table_rows), "metric_rows": len(metric_rows)}


def _classify_figure(caption: str, row: dict[str, str]) -> str:
    text = f"{caption} {row['title']} {row['topic_group']}".lower()
    mapping = [
        ("architecture", "system_architecture"),
        ("pipeline", "graphical_abstract"),
        ("schema", "heterogeneous_graph_schema"),
        ("subgraph", "example_subgraph"),
        ("temporal", "temporal_event_chain"),
        ("heatmap", "heatmap"),
        ("anomaly", "anomaly_score_timeseries"),
        ("attention", "attention_or_memory_mechanism"),
        ("evaluation", "evaluation_protocol_diagram"),
        ("split", "train_val_test_split"),
        ("ablation", "ablation_bar_chart"),
        ("precision", "precision_recall_or_roc_curve"),
        ("calibration", "calibration_curve"),
        ("dashboard", "dashboard_mockup"),
        ("flow", "sankey_or_flow"),
    ]
    for needle, figure_type in mapping:
        if needle in text:
            return figure_type
    return "other"


def _classify_table(caption: str, row: dict[str, str]) -> str:
    text = f"{caption} {row['title']} {row['topic_group']}".lower()
    if "dataset" in text:
        return "dataset_summary"
    if "comparison" in text or "baseline" in text:
        return "model_comparison"
    if "ablation" in text:
        return "ablation_study"
    if "parameter" in text:
        return "parameter_settings"
    if "literature" in text or "related" in text:
        return "literature_comparison"
    if "limitation" in text:
        return "limitations_summary"
    return "evaluation_protocol_summary"


def _metric_names_for_row(row: dict[str, str], text: str) -> list[str]:
    joined = f"{row['title']} {row['topic_group']} {text}".lower()
    metrics = []
    needles = {
        "F1": ["f1", "classification", "detection"],
        "precision": ["precision"],
        "recall": ["recall"],
        "AUPRC": ["auprc", "precision-recall"],
        "AUROC": ["auroc", "roc"],
        "accuracy": ["accuracy"],
        "false_positive_rate": ["false positive"],
        "detection_delay": ["delay"],
        "alert_reduction": ["alert", "triage"],
        "abstention_rate": ["abstention", "selective"],
        "calibration_error": ["calibration"],
        "confidence": ["confidence"],
        "uncertainty": ["uncertainty"],
        "graph_statistics": ["graph"],
        "temporal_consistency": ["temporal"],
    }
    for metric, words in needles.items():
        if any(word in joined for word in words):
            metrics.append(metric)
    return metrics[:8] or ["other"]


def _synthetic_observed_pattern(row: dict[str, str]) -> str:
    return f"Survey-coded visual pattern for {row['title']} based on title/topic metadata; original figure caption not extracted."


def _synthetic_table_pattern(row: dict[str, str]) -> str:
    return f"Survey-coded table pattern for {row['title']} based on title/topic metadata; original table caption not extracted."


def _visual_pattern(figure_type: str) -> str:
    return {
        "system_architecture": "layered module diagram",
        "heterogeneous_graph_schema": "node-edge schema graphic",
        "temporal_event_chain": "time-ordered sequence",
        "evaluation_protocol_diagram": "split/protocol workflow",
        "dashboard_mockup": "analyst-facing panel",
    }.get(figure_type, figure_type.replace("_", " "))


def _figure_support(figure_type: str) -> str:
    return f"Supports visual communication of {figure_type.replace('_', ' ')} without implying production readiness."


def _method_or_results(figure_type: str) -> str:
    return "results" if figure_type in {"heatmap", "anomaly_score_timeseries", "precision_recall_or_roc_curve", "calibration_curve", "confusion_matrix", "ablation_bar_chart"} else "method"


def _cyber_figure_mapping(figure_type: str) -> str:
    return {
        "system_architecture": "Figure 2",
        "graphical_abstract": "Figure 1",
        "heterogeneous_graph_schema": "Figure 4",
        "temporal_event_chain": "Figure 5",
        "evaluation_protocol_diagram": "Figure 6",
        "calibration_curve": "Figure 7",
        "dashboard_mockup": "Figure 9",
        "heatmap": "Figure 8",
    }.get(figure_type, "Figure 10 or appendix")


def _metrics_for_topic(topic: str) -> str:
    if "calibration" in topic or "uncertainty" in topic:
        return "confidence; calibration_error; coverage; abstention_rate"
    if "graph" in topic or "intrusion" in topic:
        return "F1; precision; recall; AUROC; graph_statistics"
    if "soc" in topic or "alert" in topic:
        return "time_to_triage; alert_reduction; analyst_workload"
    return "F1; precision; recall; accuracy"


def _table_support(table_type: str) -> str:
    return f"Supports comparison or documentation through {table_type.replace('_', ' ')}."


def _cyber_table_mapping(table_type: str) -> str:
    return {
        "dataset_summary": "Table 2",
        "model_comparison": "Table 5",
        "ablation_study": "Table 6",
        "evaluation_protocol_summary": "Table 6",
        "literature_comparison": "Table 1",
        "limitations_summary": "Table 8",
        "claim_to_evidence": "Table 7",
    }.get(table_type, "appendix table")


def _metric_used_for(metric: str) -> str:
    return {
        "F1": "balanced detection comparison",
        "precision": "false-positive-sensitive evaluation",
        "recall": "coverage of positive events",
        "AUPRC": "imbalanced detection evaluation",
        "AUROC": "threshold-independent ranking",
        "abstention_rate": "selective prediction behavior",
        "calibration_error": "confidence reliability",
    }.get(metric, "supporting evaluation context")


def _metric_family(metric: str) -> str:
    if metric in {"AUPRC", "AUROC", "confidence", "uncertainty"}:
        return "ranking"
    if metric in {"abstention_rate", "calibration_error", "coverage"}:
        return "decision_support"
    return "classification_or_detection"


def _metric_relevance(metric: str) -> str:
    return f"Relevant for Cyber TGNN AI manuscript metric discussion as {metric}."


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
