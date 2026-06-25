import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from dataset_adapters.base_adapter import STANDARD_EVENT_SCHEMA
from dataset_adapters.cloudflare_adapter import CloudflareFirewallAdapter
from run_cloudflare_pipeline import run_cloudflare_pipeline


def test_cloudflare_adapter_outputs_standard_schema():
    adapter = CloudflareFirewallAdapter()
    raw = pd.DataFrame(
        [
            {
                "datetime": "2026-06-02T10:20:30Z",
                "clientIP": "203.0.113.10",
                "clientRequestHTTPHost": "example.com",
                "clientRequestPath": "/wp-login.php",
                "action": "block",
                "description": "WordPress scan blocked",
                "source": "firewall_custom",
            }
        ]
    )

    adapted = adapter.transform(raw)

    assert list(adapted.columns) == STANDARD_EVENT_SCHEMA
    assert adapted.loc[0, "event_type"] == "connect"
    assert adapted.loc[0, "action"] == "block"
    assert adapted.loc[0, "label"] == "attack"
    assert adapted.loc[0, "attack_type"] == "wordpress_scan"


def test_cloudflare_adapter_marks_allow_as_normal():
    adapter = CloudflareFirewallAdapter()
    raw = pd.DataFrame(
        [
            {
                "datetime": "2026-06-02T10:21:30Z",
                "clientIP": "203.0.113.11",
                "clientRequestHTTPHost": "example.com",
                "clientRequestPath": "/",
                "action": "allow",
                "description": "",
                "source": "firewall_custom",
            }
        ]
    )

    adapted = adapter.transform(raw)

    assert adapted.loc[0, "label"] == "normal"
    assert adapted.loc[0, "attack_type"] == "none"


def test_cloudflare_pipeline_creates_graph_outputs():
    summary = run_cloudflare_pipeline()

    assert (PROJECT_ROOT / "data" / "raw" / "adapted_cloudflare_logs.csv").exists()
    assert (PROJECT_ROOT / "data" / "processed" / "cloudflare_clean_logs.csv").exists()
    assert (PROJECT_ROOT / "data" / "graph" / "cloudflare" / "node_table.csv").exists()
    assert (PROJECT_ROOT / "data" / "graph" / "cloudflare" / "edge_table.csv").exists()
    assert (PROJECT_ROOT / "data" / "graph" / "cloudflare" / "temporal_edges.csv").exists()
    assert summary["raw_rows"] > 0
    assert summary["adapted_rows"] >= summary["clean_rows"]
    assert summary["clean_rows"] > 0
    assert summary["edges"] > 0
    assert summary["temporal_edges"] == summary["edges"]
    assert "attack" in summary["label_distribution"]
