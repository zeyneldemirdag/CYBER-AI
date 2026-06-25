import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import run_cicids2017_full_pipeline as cicids2017_runner
from dataset_adapters.base_adapter import STANDARD_EVENT_SCHEMA
from dataset_adapters.cicids2017_full_adapter import (
    CICIDS2017FullAdapter,
    discover_cicids2017_csv_files,
    load_many,
    normalize_cicids2017_label,
)


def fixture_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ["flow-1", "10.0.0.1", 1234, "10.0.0.2", 80, 6, "2026-06-02 10:00:00", "BENIGN", 100, 4, 3],
            ["flow-2", "10.0.0.3", 1235, "10.0.0.4", 80, 6, "2026-06-02 10:01:00", "DoS Hulk", 200, 8, 2],
            ["flow-3", "10.0.0.5", 1236, "10.0.0.6", 443, 6, "2026-06-02 10:02:00", "PortScan", 300, 2, 7],
            ["flow-4", "10.0.0.7", 1237, "10.0.0.8", 443, 6, "2026-06-02 10:03:00", "Web Attack – XSS", 400, 5, 5],
            ["flow-5", "10.0.0.9", 1238, "10.0.0.10", 22, 6, "2026-06-02 10:04:00", "SSH-Patator", 500, 9, 1],
        ],
        columns=[
            "Flow ID",
            " Source IP ",
            "Source Port",
            " Destination IP",
            "Destination Port",
            "Protocol",
            " Timestamp ",
            " Label ",
            "Flow Duration",
            "Total Fwd Packets",
            "Total Backward Packets",
        ],
    )


def test_normalize_cicids2017_label_known_values():
    assert normalize_cicids2017_label("BENIGN") == "none"
    assert normalize_cicids2017_label("DoS Hulk") == "dos_hulk"
    assert normalize_cicids2017_label("DDoS") == "ddos"
    assert normalize_cicids2017_label("PortScan") == "portscan"
    assert normalize_cicids2017_label("Web Attack – XSS") == "web_attack_xss"


def test_adapter_outputs_standard_schema_and_labels():
    adapted = CICIDS2017FullAdapter().transform(fixture_df())

    assert list(adapted.columns) == STANDARD_EVENT_SCHEMA
    assert adapted.loc[0, "label"] == "normal"
    assert adapted.loc[0, "attack_type"] == "none"
    assert (adapted.loc[1:, "label"] == "attack").all()


def test_load_many_can_load_multiple_temp_csv_files(tmp_path):
    first = tmp_path / "part1.csv"
    second = tmp_path / "part2.csv"
    fixture_df().iloc[:2].to_csv(first, index=False)
    fixture_df().iloc[2:].to_csv(second, index=False)

    loaded = load_many([first, second])

    assert len(loaded) == 5


def test_discover_cicids2017_csv_files_returns_csvs(tmp_path):
    (tmp_path / "a.csv").write_text("x\n1\n", encoding="utf-8")
    (tmp_path / "b.txt").write_text("x\n1\n", encoding="utf-8")

    discovered = discover_cicids2017_csv_files(tmp_path)

    assert discovered == [tmp_path / "a.csv"]


def test_runner_skips_when_real_data_folder_is_empty(tmp_path, monkeypatch):
    empty_raw = tmp_path / "empty_cicids2017"
    empty_raw.mkdir()
    report_dir = tmp_path / "reports" / "cicids2017_full"
    monkeypatch.setattr(cicids2017_runner, "RAW_DIR", empty_raw)
    monkeypatch.setattr(cicids2017_runner, "REPORT_DIR", report_dir)
    monkeypatch.setattr(cicids2017_runner, "SKIP_OUTPUT", report_dir / "skipped_missing_files.json")

    result = cicids2017_runner.run_pipeline()

    assert result["skipped"] is True
    skip_path = report_dir / "skipped_missing_files.json"
    assert skip_path.exists()
    payload = json.loads(skip_path.read_text(encoding="utf-8"))
    assert payload["reason"] == "missing_cicids2017_csv_files"


def test_cicids2017_integration_guide_exists():
    assert (PROJECT_ROOT / "docs" / "cicids2017_integration_guide.md").exists()

