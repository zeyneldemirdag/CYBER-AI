# CICIDS2017 Raw Files

Place the original CICIDS2017 CSV files in this folder.

Large dataset files are intentionally not committed to this repository.

Expected files may include names such as:

- `Monday-WorkingHours.pcap_ISCX.csv`
- `Tuesday-WorkingHours.pcap_ISCX.csv`
- `Wednesday-workingHours.pcap_ISCX.csv`
- `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`
- `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv`
- `Friday-WorkingHours-Morning.pcap_ISCX.csv`
- `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv`
- `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`

Exact filenames may vary. The full CICIDS2017 runner discovers `*.csv` files in this directory.

If you have a local `archive.zip` in the project root, extract CSV files with:

```bash
python src/extract_cicids2017_archive.py --archive archive.zip --output-dir data/raw/cicids2017
```

Then profile and run a limited pipeline pass:

```bash
python src/profile_cicids2017_dataset.py
python src/run_cicids2017_full_pipeline.py --max-rows 200000
```

Some archives may contain flow-feature-only CSV files without source IP, destination IP, timestamp, or flow ID. The adapter can generate deterministic pseudo metadata for pipeline validation, but those pseudo values are not real network attribution.
