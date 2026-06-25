import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from run_cloudflare_json_shadow import run


def test_cloudflare_json_shadow_pipeline_is_namespaced_and_deduplicates_exports(tmp_path: Path):
    source = tmp_path / "firewall.json"
    source.write_text(
        json.dumps(
            [
                {
                    "datetime": "2026-06-21T10:00:00Z",
                    "clientIP": "203.0.113.10",
                    "clientRequestHTTPHost": "taxi.example",
                    "clientRequestHTTPMethodName": "GET",
                    "clientRequestPath": "/wp-login.php",
                    "clientRequestQuery": "?gad_campaignid=campaign-1&gclid=private-click-token",
                    "clientRefererHost": "www.google.com",
                    "rayName": "ray-test-1",
                    "action": "block",
                    "description": "custom firewall rule",
                },
                {
                    "datetime": "2026-06-21T10:00:08Z",
                    "clientIP": "203.0.113.10",
                    "clientRequestHTTPHost": "taxi.example",
                    "clientRequestHTTPMethodName": "GET",
                    "clientRequestPath": "/wp-login.php",
                    "action": "block",
                    "description": "custom firewall rule",
                },
            ]
        ),
        encoding="utf-8",
    )

    summary = run(source, "cloudflare_test", project_root=tmp_path, duplicate_export_count=7)

    assert summary["raw_rows"] == 2
    assert summary["duplicate_exports_ignored"] == 6
    assert summary["temporal_event_links"] >= 1
    assert summary["ad_click_marker_event_count"] == 1
    clean = (tmp_path / "data" / "processed" / "cloudflare_test_clean_logs.csv").read_text(encoding="utf-8")
    assert "ad_click_id_hash" in clean
    assert "private-click-token" not in clean
    assert (tmp_path / "reports" / "cloudflare_test" / "analysis_summary.json").exists()
    assert (tmp_path / "reports" / "cloudflare_test" / "context_calibration" / "context_calibration_summary.json").exists()
    assert (tmp_path / "data" / "graph" / "cloudflare_test" / "event_chains" / "event_event_edge_table.csv").exists()
