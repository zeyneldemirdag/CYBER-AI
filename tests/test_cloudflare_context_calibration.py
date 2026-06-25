from pathlib import Path
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from anomaly.cloudflare_context_calibration import calibrate_cloudflare_anomalies


def _row(source_log_id: str, path: str, action: str, score: float, second: int, bot: str = "None") -> dict:
    return {
        "source_log_id": source_log_id,
        "timestamp": f"2026-06-19T16:14:{second:02d}",
        "src_ip": "192.0.2.10",
        "host": "example.com",
        "request_path": path,
        "action": action,
        "anomaly_score": score,
        "anomaly_level": "critical" if score >= 81 else "high",
        "verified_bot_category": bot,
    }


def test_allowed_static_asset_burst_is_contextually_reduced():
    frame = pd.DataFrame(
        [
            _row("log:1", "/styles.css", "allowed", 84.0, 10),
            _row("log:2", "/hero.jpg", "allowed", 83.0, 11),
            _row("log:3", "/app.js", "allowed", 82.0, 12),
        ]
    )

    calibrated = calibrate_cloudflare_anomalies(frame)

    assert calibrated["context_type"].eq("allowed_asset_burst").all()
    assert calibrated["calibrated_level"].eq("medium").all()
    assert calibrated["review_priority"].eq("deprioritized_context").all()
    assert (calibrated["raw_anomaly_score"] > calibrated["calibrated_score"]).all()


def test_root_request_in_static_heavy_session_is_contextually_reduced():
    frame = pd.DataFrame(
        [
            _row("log:1", "/", "allowed", 72.0, 10),
            _row("log:2", "/hero.jpg", "allowed", 83.0, 11),
            _row("log:3", "/app.js", "allowed", 82.0, 12),
        ]
    )

    calibrated = calibrate_cloudflare_anomalies(frame)
    root = calibrated[calibrated["request_path"].eq("/")].iloc[0]

    assert root["context_type"] == "allowed_page_load_burst"
    assert root["calibrated_score"] == 37.0
    assert root["review_priority"] == "deprioritized_context"


def test_mitigated_probe_cluster_retains_review_priority():
    frame = pd.DataFrame(
        [
            _row("log:1", "/wp-admin/install.php", "block", 76.0, 10),
            _row("log:2", "/wp-content/plugins/x/wp_filemanager.php", "block", 84.0, 11),
        ]
    )

    calibrated = calibrate_cloudflare_anomalies(frame)

    assert calibrated["context_type"].eq("mitigated_probe_cluster").all()
    assert calibrated["calibrated_score"].min() >= 84.0
    assert calibrated["review_priority"].isin(["priority_1_review", "priority_2_review"]).all()


def test_mitigated_random_php_burst_is_treated_as_probe_cluster():
    frame = pd.DataFrame(
        [
            _row("log:1", "/jj.php", "block", 79.0, 10),
            _row("log:2", "/dd.php", "block", 78.0, 11),
            _row("log:3", "/base.php", "block", 77.0, 12),
        ]
    )

    calibrated = calibrate_cloudflare_anomalies(frame)

    assert calibrated["context_type"].eq("mitigated_probe_cluster").all()
    assert calibrated["calibrated_score"].min() >= 85.0


def test_verified_bot_allowed_activity_is_not_escalated_from_raw_score():
    frame = pd.DataFrame([_row("log:1", "/robots.txt", "allowed", 72.0, 10, "Search Engine Crawler")])

    calibrated = calibrate_cloudflare_anomalies(frame)

    assert calibrated.loc[0, "context_type"] == "verified_bot_activity"
    assert calibrated.loc[0, "calibrated_score"] == 47.0
    assert calibrated.loc[0, "review_priority"] == "deprioritized_context"


def test_unknown_action_php_burst_requires_priority_context_review():
    frame = pd.DataFrame(
        [
            _row("log:1", "/alpha.php", "unknown", 74.0, 10),
            _row("log:2", "/file2.php", "unknown", 75.0, 11),
            _row("log:3", "/plugins.php", "unknown", 76.0, 12),
        ]
    )

    calibrated = calibrate_cloudflare_anomalies(frame)

    assert calibrated["context_type"].eq("unresolved_probe_cluster").all()
    assert calibrated["review_priority"].eq("priority_2_review").all()
    assert calibrated["action"].eq("unknown").all()


def test_unknown_action_static_heavy_session_is_reduced_but_requires_context():
    frame = pd.DataFrame(
        [
            _row("log:1", "/", "unknown", 72.0, 10),
            _row("log:2", "/hero.jpg", "unknown", 83.0, 11),
            _row("log:3", "/app.js", "unknown", 82.0, 12),
        ]
    )

    calibrated = calibrate_cloudflare_anomalies(frame)

    assert calibrated["context_type"].eq("unresolved_page_load_like_session").all()
    assert calibrated["context_adjustment"].eq(-20.0).all()
    assert calibrated["review_priority"].eq("context_required").all()
    assert calibrated["action"].eq("unknown").all()
