import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from dataset_adapters import STANDARD_EVENT_SCHEMA, CICIDSAdapter, SampleLogAdapter
from preprocessing import preprocess_logs


def test_sample_log_adapter_outputs_standard_schema():
    raw_df = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "sample_logs.csv")

    adapted_df = SampleLogAdapter().transform(raw_df)

    assert list(adapted_df.columns) == STANDARD_EVENT_SCHEMA
    assert len(adapted_df) == len(raw_df)


def test_cicids_adapter_transforms_flexible_columns_and_labels():
    raw_df = pd.DataFrame(
        {
            "Timestamp": ["2026-05-01 09:00:00", "2026-05-01 09:01:00", "2026-05-01 09:02:00"],
            "Source IP": ["10.0.0.1", "10.0.0.2", "10.0.0.3"],
            "Destination IP": ["10.0.1.1", "10.0.1.2", ""],
            "Label": ["BENIGN", "DoS Hulk", "normal"],
        }
    )

    adapted_df = CICIDSAdapter().transform(raw_df)

    assert list(adapted_df.columns) == STANDARD_EVENT_SCHEMA
    assert adapted_df.loc[0, "label"] == "normal"
    assert adapted_df.loc[0, "attack_type"] == "none"
    assert adapted_df.loc[1, "label"] == "attack"
    assert adapted_df.loc[1, "attack_type"] == "dos_hulk"
    assert adapted_df.loc[2, "label"] == "normal"
    assert adapted_df.loc[2, "attack_type"] == "none"
    assert set(adapted_df["event_type"]) == {"connect"}
    assert set(adapted_df["action"]) == {"allowed"}
    assert set(adapted_df["user"]) == {"unknown_user"}
    assert adapted_df.loc[2, "host"] == "unknown_host"


def test_cicids_adapter_supports_alternate_column_names():
    raw_df = pd.DataFrame(
        {
            "timestamp": ["2026-05-01 10:00:00"],
            "Src IP": ["172.16.0.10"],
            "Dst IP": ["172.16.0.20"],
            "label": ["PortScan"],
        }
    )

    adapted_df = CICIDSAdapter().transform(raw_df)

    assert adapted_df.loc[0, "src_ip"] == "172.16.0.10"
    assert adapted_df.loc[0, "dst_ip"] == "172.16.0.20"
    assert adapted_df.loc[0, "label"] == "attack"
    assert adapted_df.loc[0, "attack_type"] == "portscan"


def test_adapted_cicids_output_can_pass_existing_preprocessing(tmp_path):
    raw_df = pd.DataFrame(
        {
            "Timestamp": ["2026-05-01 11:00:00", "2026-05-01 11:01:00"],
            "Source IP": ["192.168.1.10", "192.168.1.11"],
            "Destination IP": ["192.168.1.20", "192.168.1.21"],
            "Label": ["benign", "Bot"],
        }
    )
    raw_path = tmp_path / "cicids_sample.csv"
    adapted_path = tmp_path / "adapted_cicids_logs.csv"
    clean_path = tmp_path / "clean_logs.csv"
    raw_df.to_csv(raw_path, index=False)

    CICIDSAdapter().run(raw_path, adapted_path)
    clean_df = preprocess_logs(adapted_path, clean_path)

    assert clean_path.exists()
    assert list(clean_df.columns)[1:] == STANDARD_EVENT_SCHEMA
    assert clean_df["source_log_id"].notna().all()
    assert clean_df["timestamp"].is_monotonic_increasing
