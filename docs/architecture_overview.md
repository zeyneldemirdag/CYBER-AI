# Architecture Overview

## Main Layers

- Data ingestion and adapter layer: `src/dataset_adapters/`
- Preprocessing layer: `src/preprocessing.py`
- Graph construction layer: `src/graph_builder.py`
- Temporal graph layer: `src/temporal_builder.py`
- Feature engineering layer: `src/ml/feature_builder.py`
- Baseline ML layer: `src/ml/evaluate_baseline.py`
- GNN-ready export layer: `src/gnn/graph_exporter.py`
- Static graph prototype layer: `src/gnn/evaluate_static_graph.py`
- Neural GNN readiness layer: `src/gnn/dependency_check.py`, `src/gnn/gnn_data_loader.py`
- SOC output layer: `src/soc/prediction_standardizer.py`
- MITRE/recommendation layer: `src/soc/soc_enrichment.py`
- Dashboard layer: `dashboard/`

```mermaid
flowchart TD
    A["Raw CSV Logs"] --> B["Dataset Adapters"]
    B --> C["Preprocessing"]
    C --> D["Graph Construction"]
    D --> E["Temporal Edges"]
    D --> F["Entity Expansion"]
    F --> G["Baseline and Graph-Enriched ML"]
    F --> H["GNN-Ready Export"]
    H --> I["Static Graph Prototype"]
    G --> J["SOC Alert Outputs"]
    I --> J
    J --> K["MITRE Mapping and Recommendations"]
    K --> L["SOC Quality Reports"]
    L --> M["Read-Only Dashboard"]
```

## Key Output Folders

- `data/processed/`
- `data/graph/`
- `data/gnn/`
- `reports/`
- `reports/soc_outputs/`
- `reports/dashboard_bundle/`
