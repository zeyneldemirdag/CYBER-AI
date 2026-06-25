from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


CAUTION = "This is a readiness smoke test, not a TGN/TGAT benchmark or production model."


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def export_optional_torch_objects(export_dir: str | Path, report_dir: str | Path, dependency_status: dict) -> dict[str, object]:
    export_dir = Path(export_dir)
    report_dir = Path(report_dir)
    if not dependency_status.get("torch_available"):
        payload = {"status": "skipped", "reason": "torch_unavailable"}
        _write_json(report_dir / "skipped_torch_export.json", payload)
        return {"torch_export_status": "skipped", "pyg_export_status": "skipped"}

    import torch

    events = pd.read_csv(export_dir / "temporal_events.csv")
    feature_schema = json.loads((export_dir / "feature_schema.json").read_text(encoding="utf-8"))
    features = torch.tensor(events[feature_schema["feature_names"]].values, dtype=torch.float32)
    labels = torch.tensor(events["label_binary"].values, dtype=torch.long)
    payload = {
        "features": features,
        "labels": labels,
        "src_node_index": torch.tensor(events["src_node_index"].values, dtype=torch.long),
        "dst_node_index": torch.tensor(events["dst_node_index"].values, dtype=torch.long),
        "timestamps": torch.tensor(events["timestamp_numeric"].values, dtype=torch.long),
        "edge_type_index": torch.tensor(events["edge_type_index"].values, dtype=torch.long),
        "split": events["split"].tolist(),
        "caution": CAUTION,
    }
    torch.save(payload, export_dir / "torch_export.pt")
    pyg_status = "skipped"
    if dependency_status.get("torch_geometric_available"):
        torch.save(payload, export_dir / "pyg_temporal_data.pt")
        pyg_status = "completed"
    else:
        _write_json(report_dir / "skipped_pyg_export.json", {"status": "skipped", "reason": "torch_geometric_unavailable"})
    return {"torch_export_status": "completed", "pyg_export_status": pyg_status}


def run_smoke_test(export_dir: str | Path, report_dir: str | Path, dependency_status: dict, epochs: int = 2) -> dict[str, object]:
    export_dir = Path(export_dir)
    report_dir = Path(report_dir)
    if not dependency_status.get("torch_available"):
        payload = {
            "status": "skipped",
            "model_type": "tiny_mlp_temporal_event_classifier",
            "reason": "torch_unavailable",
            "epochs": 0,
            "caution": CAUTION,
        }
        _write_json(report_dir / "smoke_test_result.json", payload)
        return payload

    try:
        import torch
        from torch import nn

        torch.manual_seed(42)
        feature_schema = json.loads((export_dir / "feature_schema.json").read_text(encoding="utf-8"))
        train = pd.read_csv(export_dir / "train_events.csv")
        validation = pd.read_csv(export_dir / "validation_events.csv")
        test = pd.read_csv(export_dir / "test_events.csv")
        if train.empty or validation.empty:
            raise ValueError("train or validation split is empty")

        x_train = torch.tensor(train[feature_schema["feature_names"]].values, dtype=torch.float32)
        y_train = torch.tensor(train["label_binary"].values, dtype=torch.long)
        x_val = torch.tensor(validation[feature_schema["feature_names"]].values, dtype=torch.float32)
        y_val = torch.tensor(validation["label_binary"].values, dtype=torch.long)

        model = nn.Sequential(nn.Linear(x_train.shape[1], 8), nn.ReLU(), nn.Linear(8, 2))
        optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
        loss_fn = nn.CrossEntropyLoss()
        for _ in range(epochs):
            optimizer.zero_grad()
            loss = loss_fn(model(x_train), y_train)
            loss.backward()
            optimizer.step()
        with torch.no_grad():
            preds = model(x_val).argmax(dim=1)
            accuracy = float((preds == y_val).float().mean().item())
        payload = {
            "status": "completed",
            "model_type": "tiny_mlp_temporal_event_classifier",
            "train_rows": len(train),
            "validation_rows": len(validation),
            "test_rows": len(test),
            "epochs": epochs,
            "metrics": {"validation_accuracy": accuracy},
            "caution": CAUTION,
        }
    except Exception as exc:
        payload = {
            "status": "failed",
            "model_type": "tiny_mlp_temporal_event_classifier",
            "error": str(exc),
            "epochs": 0,
            "caution": CAUTION,
        }
    _write_json(report_dir / "smoke_test_result.json", payload)
    return payload
