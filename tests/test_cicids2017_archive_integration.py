import json
import sys
import zipfile
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import run_cicids2017_full_pipeline as runner
from dataset_adapters.base_adapter import STANDARD_EVENT_SCHEMA
from dataset_adapters.cicids2017_full_adapter import (
    CICIDS2017FullAdapter,
    add_pseudo_metadata,
    detect_cicids2017_mode,
    load_many,
)
from extract_cicids2017_archive import extract_cicids2017_archive
from profile_cicids2017_dataset import profile_cicids2017_dataset


def flow_feature_only_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            [80, 101, 4, 2, 120.5, 3.2, "BENIGN"],
            [80, 205, 8, 1, 320.0, 5.1, "DDoS"],
            [443, 310, 2, 7, 88.0, 1.8, "PortScan"],
            [8080, 99, 9, 3, 510.0, 6.3, "DoS Hulk"],
            [22, 120, 5, 5, 222.0, 2.4, "Web Attack - Sql Injection"],
        ],
        columns=[
            " Destination Port ",
            " Flow Duration",
            "Total Fwd Packets",
            "Total Backward Packets",
            "Flow Bytes/s",
            "Flow Packets/s",
            " Label ",
        ],
    )


def write_fixture_csv(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    flow_feature_only_df().to_csv(path, index=False)
    return path


def test_archive_extractor_extracts_only_csv_files(tmp_path):
    archive_path = tmp_path / "archive.zip"
    output_dir = tmp_path / "raw" / "cicids2017"
    csv_path = tmp_path / "sample.csv"
    write_fixture_csv(csv_path)

    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.write(csv_path, arcname="MachineLearningCSV/MachineLearningCVE/sample.csv")
        archive.writestr("notes/readme.txt", "not a dataset")

    result = extract_cicids2017_archive(archive_path, output_dir)

    assert result["archive_found"] is True
    assert result["total_extracted"] == 1
    assert (output_dir / "sample.csv").exists()
    assert not (output_dir / "readme.txt").exists()


def test_archive_extractor_skips_missing_archive(tmp_path):
    result = extract_cicids2017_archive(tmp_path / "missing.zip", tmp_path / "out")

    assert result["archive_found"] is False
    assert result["total_extracted"] == 0


def test_flow_feature_only_mode_adds_deterministic_pseudo_metadata():
    raw = flow_feature_only_df()

    enriched = add_pseudo_metadata(raw, file_name="fixture.csv")

    assert detect_cicids2017_mode(raw) == "flow_feature_only"
    assert {"timestamp", "source_ip", "destination_ip", "host", "flow_id"}.issubset(enriched.columns)
    assert enriched["source_ip"].str.startswith("pseudo_src_").all()
    assert enriched["destination_ip"].str.startswith("pseudo_dst_port_").all()
    assert enriched["pseudo_metadata_used"].all()


def test_load_many_respects_max_rows_for_cicids2017(tmp_path):
    first = write_fixture_csv(tmp_path / "a.csv")
    second = write_fixture_csv(tmp_path / "b.csv")

    loaded = load_many([first, second], max_rows=6)

    assert len(loaded) == 6
    assert "__source_file" in loaded.columns


def test_profiler_outputs_reports_for_flow_feature_only_fixture(tmp_path):
    input_dir = tmp_path / "raw" / "cicids2017"
    report_dir = tmp_path / "reports" / "cicids2017_full"
    write_fixture_csv(input_dir / "fixture.csv")

    profile = profile_cicids2017_dataset(input_dir, report_dir)

    assert profile["available"] is True
    assert profile["files_found"] == 1
    assert profile["total_rows"] == 5
    assert profile["detected_modes_by_file"] == {"fixture.csv": "flow_feature_only"}
    assert (report_dir / "dataset_profile.json").exists()
    assert (report_dir / "label_distribution.csv").exists()
    assert (report_dir / "file_summary.csv").exists()


def test_adapter_transforms_flow_feature_only_fixture_to_standard_schema():
    adapted = CICIDS2017FullAdapter().transform(flow_feature_only_df())

    assert list(adapted.columns) == STANDARD_EVENT_SCHEMA
    assert adapted.loc[0, "label"] == "normal"
    assert adapted.loc[0, "attack_type"] == "none"
    assert (adapted.loc[1:, "label"] == "attack").all()
    assert (adapted["event_type"] == "flow").all()


def test_full_runner_processes_flow_feature_only_fixture(tmp_path, monkeypatch):
    input_dir = tmp_path / "raw" / "cicids2017"
    report_dir = tmp_path / "reports" / "cicids2017_full"
    graph_dir = tmp_path / "graph" / "cicids2017"
    adapted_output = tmp_path / "raw" / "adapted_cicids2017_logs.csv"
    clean_output = tmp_path / "processed" / "cicids2017_clean_logs.csv"
    temporal_output = graph_dir / "temporal_edges.csv"
    write_fixture_csv(input_dir / "fixture.csv")

    monkeypatch.setattr(runner, "REPORT_DIR", report_dir)
    monkeypatch.setattr(runner, "ADAPTED_OUTPUT", adapted_output)
    monkeypatch.setattr(runner, "CLEAN_OUTPUT", clean_output)
    monkeypatch.setattr(runner, "GRAPH_DIR", graph_dir)
    monkeypatch.setattr(runner, "TEMPORAL_OUTPUT", temporal_output)
    monkeypatch.setattr(runner, "SKIP_OUTPUT", report_dir / "skipped_missing_files.json")
    monkeypatch.setattr(runner, "SUMMARY_OUTPUT", report_dir / "pipeline_summary.json")

    summary = runner.run_pipeline(input_dir=input_dir, max_rows=4)

    assert summary["skipped"] is False
    assert summary["raw_rows_loaded"] == 4
    assert summary["pseudo_metadata_used"] is True
    assert adapted_output.exists()
    assert clean_output.exists()
    assert (graph_dir / "node_table.csv").exists()
    assert (graph_dir / "edge_table.csv").exists()
    assert temporal_output.exists()

    pipeline_summary = json.loads((report_dir / "pipeline_summary.json").read_text(encoding="utf-8"))
    readiness = json.loads((report_dir / "benchmark_readiness_summary.json").read_text(encoding="utf-8"))
    adapted = pd.read_csv(adapted_output)

    assert pipeline_summary["mode_counts"] == {"flow_feature_only": 1}
    assert readiness["dataset_available"] is True
    assert list(adapted.columns) == STANDARD_EVENT_SCHEMA
