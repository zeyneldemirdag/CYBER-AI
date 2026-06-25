# CICIDS2017 Full Integration Guide

## Purpose

This guide explains how Cyber TGNN AI is prepared to process full CICIDS2017 CSV exports when the dataset files are available locally.

## Dataset Files Are Not Included

The CICIDS2017 dataset files are large and are intentionally not committed to this repository. This project does not download CICIDS2017 automatically.

## Where To Place CSV Files

Place original CICIDS2017 CSV files under:

```text
data/raw/cicids2017/
```

If you have a local archive named `archive.zip` in the project root, extract CSV files with:

```bash
python src/extract_cicids2017_archive.py --archive archive.zip --output-dir data/raw/cicids2017
```

The extractor only copies `.csv` files and skips non-CSV archive members. It does not download the dataset.

## Expected File Layout

Filenames may vary, but common CICIDS2017 files include:

```text
data/raw/cicids2017/Monday-WorkingHours.pcap_ISCX.csv
data/raw/cicids2017/Tuesday-WorkingHours.pcap_ISCX.csv
data/raw/cicids2017/Wednesday-workingHours.pcap_ISCX.csv
data/raw/cicids2017/Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv
data/raw/cicids2017/Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv
data/raw/cicids2017/Friday-WorkingHours-Morning.pcap_ISCX.csv
data/raw/cicids2017/Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv
data/raw/cicids2017/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
```

The runner discovers `*.csv` files in the folder.

## Flow-Feature-Only CSV Mode

Some CICIDS2017 archives or exports may contain flow-feature-only CSV files that include labels and numeric flow features but do not include packet metadata such as source IP, destination IP, timestamp, or flow ID.

When this happens, the adapter uses deterministic pseudo metadata:

- `timestamp` is generated from a fixed CICIDS2017-era base time plus row order.
- `src_ip` is generated as a stable `pseudo_src_*` token.
- `dst_ip` and `host` are derived from `Destination Port` when available.
- `flow_id` is generated as a stable `pseudo_flow_*` token.

This keeps the preprocessing, graph construction, and temporal edge pipeline testable without inventing real network attribution. Pseudo metadata is for benchmark plumbing only and should not be interpreted as real IP identity.

## Supported Columns

The full adapter normalizes messy CICIDS2017 column names by stripping whitespace, lowercasing, and replacing spaces/special characters with underscores.

Supported common columns include:

- `Flow ID`
- `Source IP`
- `Source Port`
- `Destination IP`
- `Destination Port`
- `Protocol`
- `Timestamp`
- `Label`
- `Flow Duration`
- `Total Fwd Packets`
- `Total Backward Packets`
- `Flow Bytes/s`
- `Flow Packets/s`
- `SYN Flag Count`
- `ACK Flag Count`
- `RST Flag Count`
- `Fwd Packet Length Mean`
- `Bwd Packet Length Mean`

## Standard Schema Mapping

| CICIDS2017 field | Standard field | Notes |
| --- | --- | --- |
| `Timestamp` | `timestamp` | Flow timestamp. |
| `Source IP` | `src_ip` | Flow source IP. |
| `Destination IP` | `dst_ip` | Flow destination IP. |
| none | `user` | Defaults to `unknown_user`. |
| `Destination IP` | `host` | Destination IP used as host-like entity. |
| fixed value | `event_type` | Uses `flow`. |
| `Label` | `action` | `allow` for BENIGN, `observed` for non-benign. |
| `Label` | `label` | BENIGN -> normal, all others -> attack. |
| `Label` | `attack_type` | Normalized benchmark label. |

## Attack Type Normalization

- `BENIGN` -> `none`
- `DoS Hulk` -> `dos_hulk`
- `DDoS` -> `ddos`
- `PortScan` -> `portscan`
- `Bot` -> `bot`
- `Infiltration` -> `infiltration`
- `Web Attack - Brute Force` -> `web_attack_brute_force`
- `Web Attack - XSS` -> `web_attack_xss`
- `Web Attack - Sql Injection` -> `web_attack_sql_injection`
- `FTP-Patator` -> `ftp_patator`
- `SSH-Patator` -> `ssh_patator`
- `Heartbleed` -> `heartbleed`
- unknown labels -> normalized token

## How To Run

Profile the local files first:

```bash
python src/profile_cicids2017_dataset.py
```

Run a default limited pipeline pass:

```bash
python src/run_cicids2017_full_pipeline.py
```

Run a larger limited pass:

```bash
python src/run_cicids2017_full_pipeline.py --max-rows 200000
```

Run all available rows only when memory and runtime are acceptable:

```bash
python src/run_cicids2017_full_pipeline.py --full
```

## Stratified Benchmark Subset

The first limited CICIDS2017 run may be dominated by whichever file is processed first. In the current local archive, the 200,000-row limited run is useful for pipeline validation but is dominated by DDoS/benign labels.

The stratified subset builder samples across labels and files to prepare a more representative benchmark subset without reading the full dataset into memory at once. It does not train models and does not produce final benchmark metrics yet.

Profile available labels and files:

```bash
python src/build_cicids2017_stratified_subset.py --profile-only
```

Build a deterministic subset:

```bash
python src/build_cicids2017_stratified_subset.py --max-per-label 20000 --max-benign 40000 --max-total 250000
```

Build the subset and run adaptation, preprocessing, graph construction, and temporal edge generation:

```bash
python src/build_cicids2017_stratified_subset.py --max-per-label 20000 --max-benign 40000 --max-total 250000 --run-pipeline
```

Expected outputs include:

```text
data/raw/cicids2017_stratified_subset.csv
data/raw/adapted_cicids2017_stratified_logs.csv
data/processed/cicids2017_stratified_clean_logs.csv
data/graph/cicids2017_stratified/
reports/cicids2017_full/stratified_subset_summary.json
reports/cicids2017_full/stratified_label_distribution.csv
reports/cicids2017_full/stratified_attack_type_distribution.csv
reports/cicids2017_full/stratified_file_contribution.csv
```

If pseudo metadata is used, graph/temporal outputs represent deterministic benchmark plumbing, not real network topology.

## Missing File Behavior

If no CSV files exist under `data/raw/cicids2017/`, the runner exits successfully and writes:

```text
reports/cicids2017_full/skipped_missing_files.json
reports/cicids2017_full/dataset_profile.json
reports/cicids2017_full/benchmark_readiness_summary.json
```

## Limitations

- No dataset download.
- No production claim.
- Labels are benchmark labels, not real-world confirmed attribution.
- Full benchmark metrics require a later sprint.

## Future Work

- Full benchmark evaluation.
- Temporal train/test split.
- Baseline vs graph-enriched vs TGNN-style comparison.
- Anomaly scoring on full CICIDS2017.
