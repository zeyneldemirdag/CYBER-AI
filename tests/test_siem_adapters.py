import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from dataset_adapters import STANDARD_EVENT_SCHEMA, SplunkExportAdapter, WazuhAlertAdapter
from run_splunk_sample_pipeline import run_pipeline as run_splunk_pipeline
from run_wazuh_sample_pipeline import run_pipeline as run_wazuh_pipeline


def test_splunk_adapter_loads_sample_csv_and_outputs_standard_schema():
    adapter = SplunkExportAdapter()
    raw_df = adapter.load(PROJECT_ROOT / "data" / "raw" / "splunk_sample_export.csv")
    adapted_df = adapter.transform(raw_df)

    assert not raw_df.empty
    assert list(adapted_df.columns) == STANDARD_EVENT_SCHEMA


def test_splunk_adapter_infers_attack_rows():
    adapter = SplunkExportAdapter()
    raw_df = adapter.load(PROJECT_ROOT / "data" / "raw" / "splunk_sample_export.csv")
    adapted_df = adapter.transform(raw_df)

    assert (adapted_df["label"] == "attack").any()
    assert set(adapted_df["attack_type"]) - {"none"}


def test_wazuh_adapter_loads_sample_json_and_outputs_standard_schema():
    adapter = WazuhAlertAdapter()
    raw_df = adapter.load(PROJECT_ROOT / "data" / "raw" / "wazuh_sample_alerts.json")
    adapted_df = adapter.transform(raw_df)

    assert not raw_df.empty
    assert list(adapted_df.columns) == STANDARD_EVENT_SCHEMA


def test_wazuh_adapter_infers_attack_rows():
    adapter = WazuhAlertAdapter()
    raw_df = adapter.load(PROJECT_ROOT / "data" / "raw" / "wazuh_sample_alerts.json")
    adapted_df = adapter.transform(raw_df)

    assert (adapted_df["label"] == "attack").any()
    assert set(adapted_df["attack_type"]) - {"none"}


def test_splunk_runner_creates_temporal_edges():
    summary = run_splunk_pipeline()

    assert summary["temporal_edges"] > 0
    assert (PROJECT_ROOT / "data" / "graph" / "splunk" / "temporal_edges.csv").exists()


def test_wazuh_runner_creates_temporal_edges():
    summary = run_wazuh_pipeline()

    assert summary["temporal_edges"] > 0
    assert (PROJECT_ROOT / "data" / "graph" / "wazuh" / "temporal_edges.csv").exists()


def test_siem_mapping_document_exists():
    assert (PROJECT_ROOT / "docs" / "siem_adapter_mapping.md").exists()

