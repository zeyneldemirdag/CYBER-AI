import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import build_cicids2017_stratified_subset as stratified
from dataset_adapters.base_adapter import STANDARD_EVENT_SCHEMA


def fixture_frame(labels: list[str]) -> pd.DataFrame:
    rows = []
    for index, label in enumerate(labels):
        rows.append(
            {
                "Destination Port": 80 + index,
                "Flow Duration": 100 + index,
                "Total Fwd Packets": 4 + index,
                "Total Backward Packets": 2 + index,
                "Flow Bytes/s": 120.5 + index,
                "Flow Packets/s": 3.2 + index,
                "Label": label,
            }
        )
    return pd.DataFrame(rows)


def write_fixture_files(input_dir: Path) -> None:
    input_dir.mkdir(parents=True, exist_ok=True)
    fixture_frame(["BENIGN", "DDoS", "DDoS", "PortScan"]).to_csv(input_dir / "file1.csv", index=False)
    fixture_frame(["BENIGN", "Web Attack - XSS", "SSH-Patator", "DoS Hulk", "Heartbleed"]).to_csv(
        input_dir / "file2.csv",
        index=False,
    )


def test_stratified_subset_builder_creates_reports_and_respects_quotas(tmp_path):
    input_dir = tmp_path / "raw" / "cicids2017"
    output_csv = tmp_path / "raw" / "cicids2017_stratified_subset.csv"
    report_dir = tmp_path / "reports" / "cicids2017_full"
    write_fixture_files(input_dir)

    summary = stratified.build_stratified_subset(
        input_dir=input_dir,
        output_csv=output_csv,
        max_per_label=1,
        max_benign=1,
        max_total=10,
        random_seed=7,
        report_dir=report_dir,
    )

    subset = pd.read_csv(output_csv)
    attack_counts = summary["attack_type_distribution"]

    assert output_csv.exists()
    assert summary["total_rows_selected"] == len(subset)
    assert attack_counts["none"] == 1
    assert attack_counts["ddos"] == 1
    assert attack_counts["portscan"] == 1
    assert attack_counts["web_attack_xss"] == 1
    assert attack_counts["ssh_patator"] == 1
    assert attack_counts["dos_hulk"] == 1
    assert attack_counts["heartbleed"] == 1
    assert len(summary["files_used"]) == 2
    assert (report_dir / "stratified_subset_summary.json").exists()
    assert (report_dir / "stratified_label_distribution.csv").exists()
    assert (report_dir / "stratified_attack_type_distribution.csv").exists()
    assert (report_dir / "stratified_file_contribution.csv").exists()


def test_stratified_profile_only_does_not_write_subset(tmp_path):
    input_dir = tmp_path / "raw" / "cicids2017"
    output_csv = tmp_path / "raw" / "cicids2017_stratified_subset.csv"
    report_dir = tmp_path / "reports" / "cicids2017_full"
    write_fixture_files(input_dir)

    profile = stratified.build_stratified_subset(
        input_dir=input_dir,
        output_csv=output_csv,
        profile_only=True,
        report_dir=report_dir,
    )

    assert profile["profile_only"] is True
    assert profile["files_found"] == 2
    assert not output_csv.exists()
    assert (report_dir / "stratified_profile_only.json").exists()


def test_stratified_subset_safe_skips_without_csv_files(tmp_path):
    input_dir = tmp_path / "empty"
    report_dir = tmp_path / "reports" / "cicids2017_full"

    summary = stratified.build_stratified_subset(input_dir=input_dir, report_dir=report_dir)

    assert summary["skipped"] is True
    assert summary["files_found"] == 0
    assert (report_dir / "stratified_subset_summary.json").exists()


def test_stratified_run_pipeline_creates_graph_outputs(tmp_path, monkeypatch):
    input_dir = tmp_path / "raw" / "cicids2017"
    output_csv = tmp_path / "raw" / "cicids2017_stratified_subset.csv"
    adapted_output = tmp_path / "raw" / "adapted_cicids2017_stratified_logs.csv"
    clean_output = tmp_path / "processed" / "cicids2017_stratified_clean_logs.csv"
    graph_dir = tmp_path / "graph" / "cicids2017_stratified"
    temporal_output = graph_dir / "temporal_edges.csv"
    report_dir = tmp_path / "reports" / "cicids2017_full"
    write_fixture_files(input_dir)

    monkeypatch.setattr(stratified, "DEFAULT_ADAPTED_OUTPUT", adapted_output)
    monkeypatch.setattr(stratified, "DEFAULT_CLEAN_OUTPUT", clean_output)
    monkeypatch.setattr(stratified, "DEFAULT_GRAPH_DIR", graph_dir)
    monkeypatch.setattr(stratified, "DEFAULT_TEMPORAL_OUTPUT", temporal_output)

    summary = stratified.build_stratified_subset(
        input_dir=input_dir,
        output_csv=output_csv,
        max_per_label=2,
        max_benign=2,
        max_total=20,
        run_pipeline=True,
        report_dir=report_dir,
    )

    adapted = pd.read_csv(adapted_output)
    saved_summary = json.loads((report_dir / "stratified_subset_summary.json").read_text(encoding="utf-8"))

    assert summary["pipeline_run"] is True
    assert summary["pseudo_metadata_used"] is True
    assert adapted_output.exists()
    assert clean_output.exists()
    assert temporal_output.exists()
    assert list(adapted.columns) == STANDARD_EVENT_SCHEMA
    assert saved_summary["temporal_edges"] > 0
