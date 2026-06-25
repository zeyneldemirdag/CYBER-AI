# Demo Runbook

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Validate

```bash
python -m pytest
```

## Demo Commands

```bash
python src/run_cicids_pipeline.py
python src/run_sprint3_graph_expansion.py
python src/run_sprint4_baseline.py
python src/run_sprint5_graph_feature_comparison.py
python src/run_sprint6_gnn_export.py
python src/run_sprint7_static_graph.py
python src/run_sprint8a_gnn_readiness.py
python src/run_sprint8b_prediction_outputs.py
python src/run_sprint9_mitre_recommendations.py
python src/run_sprint10_soc_quality.py
python src/run_sprint11_dashboard_export.py
streamlit run dashboard/streamlit_app.py
```

## Expected Key Outputs

- `reports/dashboard_bundle/dashboard_summary.json`
- `reports/soc_outputs/`
- `data/gnn/`
- `docs/`
- `demo_package/`

## Troubleshooting

- If Streamlit is not found, run `pip install -r requirements.txt`.
- If optional torch/PyG dependencies are unavailable, Sprint-8A safely writes skipped readiness reports.
- The dashboard is read-only and does not execute response actions.
