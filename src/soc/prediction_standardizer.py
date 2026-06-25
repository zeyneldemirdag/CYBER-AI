import json
from pathlib import Path

import pandas as pd

try:
    from soc.explanation_engine import generate_human_explanation, generate_reason_features
    from soc.risk_scoring import compute_confidence_score, compute_risk_score, risk_level_from_score
except ModuleNotFoundError:
    from explanation_engine import generate_human_explanation, generate_reason_features
    from risk_scoring import compute_confidence_score, compute_risk_score, risk_level_from_score


PREFERRED_MODEL_COLUMNS = [
    ("static_random_forest_prediction", "static_random_forest_probability"),
    ("random_forest_prediction", "random_forest_probability"),
    ("static_logistic_regression_prediction", "static_logistic_regression_probability"),
    ("logistic_regression_prediction", "logistic_regression_probability"),
]
REQUIRED_OUTPUT_FIELDS = [
    "alert_id",
    "source_log_id",
    "model_source",
    "predicted_label",
    "predicted_binary",
    "probability",
    "confidence_score",
    "risk_score",
    "risk_level",
    "true_label",
    "true_binary_target",
    "attack_type",
    "event_type",
    "src_ip",
    "dst_ip",
    "user",
    "host",
    "edge_types_joined",
    "signal_keywords",
    "top_reason_features",
    "explanation",
]


def standardize_predictions(
    predictions_path: str | Path,
    output_dir: str | Path,
    model_source: str,
    feature_dataset_path: str | Path | None = None,
    metrics_path: str | Path | None = None,
    clean_logs_path: str | Path | None = None,
    edge_table_path: str | Path | None = None,
) -> dict:
    predictions = pd.read_csv(predictions_path)
    prediction_column, probability_column = _select_prediction_columns(predictions)
    enriched = _merge_feature_dataset(predictions, feature_dataset_path)
    enriched = _merge_clean_logs(enriched, clean_logs_path)
    enriched = _merge_edge_signals(enriched, edge_table_path)

    records = []
    for index, row in enriched.reset_index(drop=True).iterrows():
        row_dict = row.to_dict()
        predicted_binary = int(row_dict[prediction_column])
        probability = float(row_dict.get(probability_column, predicted_binary))
        predicted_label = "attack" if predicted_binary == 1 else "normal"
        attack_type = _attack_type_for_row(row_dict, predicted_label)
        confidence = compute_confidence_score(probability)
        chain_signal = _chain_signal(row_dict)
        risk_score = compute_risk_score(probability, predicted_binary, attack_type, confidence, chain_signal=chain_signal)
        risk_level = risk_level_from_score(risk_score)

        record = {
            "alert_id": f"alert:{index + 1:06d}",
            "source_log_id": row_dict["source_log_id"],
            "model_source": model_source,
            "predicted_label": predicted_label,
            "predicted_binary": predicted_binary,
            "probability": round(probability, 6),
            "confidence_score": confidence,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "true_label": row_dict.get("true_label", "unknown"),
            "true_binary_target": int(row_dict.get("true_binary_target", -1)),
            "attack_type": attack_type,
            "event_type": _clean_value(row_dict.get("event_type", "")),
            "src_ip": _clean_value(row_dict.get("src_ip", "")),
            "dst_ip": _clean_value(row_dict.get("dst_ip", "")),
            "user": _clean_value(row_dict.get("user", "")),
            "host": _clean_value(row_dict.get("host", "")),
            "edge_types_joined": _clean_value(row_dict.get("edge_types_joined", "")),
        }
        record["signal_keywords"] = _build_signal_keywords({**row_dict, **record})
        reason_context = {**row_dict, **record}
        record["top_reason_features"] = generate_reason_features(reason_context)
        record["explanation"] = generate_human_explanation(record)
        records.append(record)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_df = pd.DataFrame(records, columns=REQUIRED_OUTPUT_FIELDS)
    output_df.to_csv(output_dir / "prediction_output.csv", index=False)
    _write_json(output_dir / "prediction_output.json", records)

    summary = _build_summary(
        output_df,
        model_source,
        prediction_column,
        probability_column,
        metrics_path,
    )
    _write_json(output_dir / "prediction_summary.json", summary)
    return summary


def _select_prediction_columns(predictions: pd.DataFrame) -> tuple[str, str]:
    for prediction_column, probability_column in PREFERRED_MODEL_COLUMNS:
        if prediction_column in predictions.columns and probability_column in predictions.columns:
            return prediction_column, probability_column
    raise ValueError("No supported prediction/probability column pair found in predictions.csv")


def _merge_feature_dataset(predictions: pd.DataFrame, feature_dataset_path: str | Path | None) -> pd.DataFrame:
    if feature_dataset_path is None or not Path(feature_dataset_path).exists():
        return predictions.copy()

    features = pd.read_csv(feature_dataset_path)
    if "source_log_id" not in features.columns:
        return predictions.copy()

    feature_columns = [column for column in features.columns if column not in predictions.columns or column == "source_log_id"]
    return predictions.merge(features[feature_columns], how="left", on="source_log_id")


def _merge_clean_logs(predictions: pd.DataFrame, clean_logs_path: str | Path | None) -> pd.DataFrame:
    if clean_logs_path is None or not Path(clean_logs_path).exists():
        return predictions

    clean_logs = pd.read_csv(clean_logs_path)
    required_columns = ["source_log_id", "attack_type", "event_type", "src_ip", "dst_ip", "user", "host"]
    available_columns = [column for column in required_columns if column in clean_logs.columns]
    if "source_log_id" not in available_columns:
        return predictions

    clean_logs = clean_logs[available_columns].drop_duplicates("source_log_id")
    merge_columns = [column for column in clean_logs.columns if column not in predictions.columns or column == "source_log_id"]
    return predictions.merge(clean_logs[merge_columns], how="left", on="source_log_id")


def _merge_edge_signals(predictions: pd.DataFrame, edge_table_path: str | Path | None) -> pd.DataFrame:
    if edge_table_path is None or not Path(edge_table_path).exists():
        return predictions

    edges = pd.read_csv(edge_table_path)
    if edges.empty or "source_log_id" not in edges.columns or "edge_type" not in edges.columns:
        return predictions

    entity_edges = {"user_to_host", "src_ip_to_dst_ip", "user_to_dst_ip", "host_to_dst_ip"}
    edge_signals = edges.groupby("source_log_id").agg(
        edge_types_joined=("edge_type", lambda values: "|".join(sorted(set(str(value) for value in values)))),
        has_failed_login=("edge_type", lambda values: int("failed_login" in set(values))),
        has_login=("edge_type", lambda values: int("login" in set(values))),
        has_lateral_connection=("edge_type", lambda values: int("lateral_connection" in set(values))),
        has_connect=("edge_type", lambda values: int("connect" in set(values))),
        has_entity_edges=("edge_type", lambda values: int(bool(set(values).intersection(entity_edges)))),
    ).reset_index()

    merge_columns = [column for column in edge_signals.columns if column not in predictions.columns or column == "source_log_id"]
    return predictions.merge(edge_signals[merge_columns], how="left", on="source_log_id")


def _attack_type_for_row(row: dict, predicted_label: str) -> str:
    attack_type = row.get("attack_type")
    if attack_type is not None and str(attack_type).strip() and str(attack_type).lower() != "nan":
        return str(attack_type).strip().lower()
    return "unknown" if predicted_label == "attack" else "none"


def _build_signal_keywords(row: dict) -> list[str]:
    keywords = set()
    for field in ["attack_type", "event_type", "edge_types_joined"]:
        for token in _tokenize_signal_text(row.get(field, "")):
            keywords.add(token)

    risk_level = str(row.get("risk_level", "")).strip().lower()
    if risk_level in {"high", "critical"}:
        keywords.add(f"{risk_level}_risk")

    reason_features = row.get("top_reason_features", [])
    if isinstance(reason_features, list):
        for reason in reason_features:
            if isinstance(reason, dict):
                for token in _tokenize_signal_text(f"{reason.get('feature', '')} {reason.get('reason', '')}"):
                    keywords.add(token)
    else:
        for token in _tokenize_signal_text(reason_features):
            keywords.add(token)

    for token in _tokenize_signal_text(row.get("explanation", "")):
        keywords.add(token)
    return sorted(keyword for keyword in keywords if keyword and keyword != "none")


def _tokenize_signal_text(value: object) -> list[str]:
    text = str(value).strip().lower()
    if not text or text == "nan":
        return []
    replacements = {
        "dos hulk": "dos_hulk",
        "port scan": "portscan",
        "failed-login": "failed_login",
        "failed login": "failed_login",
        "successful login": "login",
        "lateral movement": "lateral_connection",
    }
    for source, target in replacements.items():
        text = text.replace(source, target)

    known = [
        "failed_login",
        "login",
        "successful_login_after_failures",
        "lateral_connection",
        "portscan",
        "port_scan",
        "dos_hulk",
        "ddos",
        "dos",
        "bot",
        "high_risk",
        "critical_risk",
    ]
    return [keyword for keyword in known if keyword in text]


def _clean_value(value: object) -> str:
    text = str(value).strip()
    return "" if not text or text.lower() == "nan" else text


def _chain_signal(row: dict) -> float:
    signal_features = [
        "prior_failed_logins_same_user_5m",
        "prior_failed_logins_same_src_ip_5m",
        "successful_login_after_failures_5m",
        "lateral_after_login_10m",
    ]
    score = 0.0
    for feature in signal_features:
        try:
            score += 0.25 if float(row.get(feature, 0)) > 0 else 0.0
        except (TypeError, ValueError):
            continue
    return min(score, 1.0)


def _build_summary(
    output_df: pd.DataFrame,
    model_source: str,
    prediction_column: str,
    probability_column: str,
    metrics_path: str | Path | None,
) -> dict:
    metrics_snapshot = None
    if metrics_path is not None and Path(metrics_path).exists():
        with Path(metrics_path).open("r", encoding="utf-8") as metrics_file:
            metrics_snapshot = json.load(metrics_file)

    return {
        "model_source": model_source,
        "total_predictions": int(len(output_df)),
        "predicted_attack_count": int((output_df["predicted_binary"] == 1).sum()),
        "predicted_normal_count": int((output_df["predicted_binary"] == 0).sum()),
        "average_risk_score": round(float(output_df["risk_score"].mean()), 3) if len(output_df) else 0.0,
        "risk_level_counts": {str(key): int(value) for key, value in output_df["risk_level"].value_counts().to_dict().items()},
        "used_prediction_column": prediction_column,
        "used_probability_column": probability_column,
        "metrics_snapshot": metrics_snapshot,
    }


def _write_json(path: Path, value: object) -> None:
    with path.open("w", encoding="utf-8") as output_file:
        json.dump(value, output_file, indent=2, sort_keys=True)
