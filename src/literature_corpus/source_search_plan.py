from __future__ import annotations


SEARCH_TOPICS = [
    ("soc_alert_fatigue_analyst_support", "soc alert fatigue analyst support"),
    ("security_telemetry_correlation", "security telemetry correlation graph"),
    ("provenance_graph_security", "provenance graph security attack"),
    ("graph_intrusion_detection", "graph intrusion detection cybersecurity"),
    ("heterogeneous_graph_cyber", "heterogeneous graph cyber attack detection"),
    ("temporal_gnn", "temporal graph neural network dynamic graph"),
    ("temporal_graph_benchmark", "temporal graph benchmark dynamic graph"),
    ("log_anomaly_detection", "log anomaly detection deep learning"),
    ("calibration_abstention_uncertainty", "calibration uncertainty abstention selective prediction"),
    ("privacy_log_anonymization", "privacy preserving log anonymization"),
    ("soc_visual_analytics", "cybersecurity dashboard SOC visual analytics"),
    ("attack_chain_sequence_modeling", "attack chain multi stage sequence cybersecurity"),
]


FIGURE_TAXONOMY = [
    "system_architecture",
    "graphical_abstract",
    "sequence_timeline",
    "lifecycle_diagram",
    "heterogeneous_graph_schema",
    "example_subgraph",
    "temporal_event_chain",
    "heatmap",
    "temporal_intensity_candlestick",
    "anomaly_score_timeseries",
    "attention_or_memory_mechanism",
    "evaluation_protocol_diagram",
    "train_val_test_split",
    "ablation_bar_chart",
    "confidence_coverage_curve",
    "precision_recall_or_roc_curve",
    "calibration_curve",
    "confusion_matrix",
    "table_as_figure",
    "dashboard_mockup",
    "claim_to_evidence_matrix",
    "sankey_or_flow",
    "other",
]


TABLE_TAXONOMY = [
    "dataset_summary",
    "model_comparison",
    "ablation_study",
    "evaluation_protocol_summary",
    "literature_comparison",
    "parameter_settings",
    "case_study_summary",
    "limitations_summary",
    "qualitative_error_analysis",
    "claim_to_evidence",
    "other",
]


METRIC_TAXONOMY = [
    "F1",
    "precision",
    "recall",
    "AUPRC",
    "AUROC",
    "accuracy",
    "false_positive_rate",
    "false_alarm_rate",
    "detection_delay",
    "time_to_triage",
    "alert_reduction",
    "analyst_workload",
    "coverage",
    "abstention_rate",
    "calibration_error",
    "confidence",
    "uncertainty",
    "graph_statistics",
    "temporal_consistency",
    "other",
]


def search_methodology_text() -> str:
    return (
        "The Sprint-40 corpus uses metadata-first discovery from existing verified project reference files and "
        "legal open-access APIs, with arXiv API queries used for reproducible recent-source discovery. Crossref, "
        "OpenAlex, Semantic Scholar, DOI pages, and official venue pages are allowed future enrichment sources. "
        "PDFs are downloaded only when an official open-access PDF URL is available, primarily arXiv PDF URLs. "
        "Unverified or paywalled PDFs are not downloaded."
    )
