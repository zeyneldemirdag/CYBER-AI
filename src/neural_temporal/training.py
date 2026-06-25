from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn


def frame_to_tensors(frame: pd.DataFrame, feature_names: list[str], device: torch.device) -> dict[str, torch.Tensor]:
    return {
        "features": torch.tensor(frame[feature_names].values, dtype=torch.float32, device=device),
        "labels": torch.tensor(frame["label_binary"].values, dtype=torch.float32, device=device),
        "src_node_index": torch.tensor(frame["src_node_index"].values, dtype=torch.long, device=device),
        "dst_node_index": torch.tensor(frame["dst_node_index"].values, dtype=torch.long, device=device),
        "edge_type_index": torch.tensor(frame["edge_type_index"].values, dtype=torch.long, device=device),
        "delta_src": torch.tensor(frame["source_node_event_count_before"].values, dtype=torch.float32, device=device),
        "delta_dst": torch.tensor(frame["destination_node_event_count_before"].values, dtype=torch.float32, device=device),
        "timestamp_numeric": torch.tensor(frame["timestamp_numeric"].values, dtype=torch.float32, device=device),
    }


def pos_weight_from_train(train: pd.DataFrame) -> torch.Tensor:
    positives = max(1, int((train["label_binary"] == 1).sum()))
    negatives = max(1, int((train["label_binary"] == 0).sum()))
    return torch.tensor([negatives / positives], dtype=torch.float32)


def predict_probabilities(
    model: nn.Module,
    frame: pd.DataFrame,
    feature_names: list[str],
    device: torch.device,
    model_type: str,
    history_frame: pd.DataFrame | None = None,
) -> np.ndarray:
    model.eval()
    tensors = frame_to_tensors(frame, feature_names, device)
    with torch.no_grad():
        if model_type == "temporal_memory":
            memory = model.initial_memory(device)
            if history_frame is not None and len(history_frame) > 0:
                history_tensors = frame_to_tensors(history_frame, feature_names, device)
                _, memory = model.forward_sequence(history_tensors, memory)
            logits, _ = model.forward_sequence(tensors, memory)
        else:
            logits = model(**tensors)
        return torch.sigmoid(logits).detach().cpu().numpy()


def train_model(
    model: nn.Module,
    model_type: str,
    train: pd.DataFrame,
    validation: pd.DataFrame,
    feature_names: list[str],
    output_dir: str | Path,
    device: torch.device,
    epochs: int = 10,
    patience: int = 3,
    learning_rate: float = 0.001,
    weight_decay: float = 0.0001,
    batch_events: int = 256,
    history_replay: bool = True,
) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    model.to(device)
    weight = pos_weight_from_train(train).to(device)
    loss_fn = nn.BCEWithLogitsLoss(pos_weight=weight)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    best_loss = float("inf")
    best_epoch = 0
    stale = 0
    history = []
    started = time.time()

    for epoch in range(1, epochs + 1):
        model.train()
        losses = []
        if model_type == "temporal_memory":
            memory = model.initial_memory(device)
            for start in range(0, len(train), batch_events):
                batch = frame_to_tensors(train.iloc[start : start + batch_events], feature_names, device)
                optimizer.zero_grad()
                logits, memory = model.forward_sequence(batch, memory.detach())
                loss = loss_fn(logits, batch["labels"])
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                losses.append(float(loss.item()))
        else:
            for start in range(0, len(train), batch_events):
                batch = frame_to_tensors(train.iloc[start : start + batch_events], feature_names, device)
                optimizer.zero_grad()
                logits = model(**batch)
                loss = loss_fn(logits, batch["labels"])
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                losses.append(float(loss.item()))

        validation_history = train if model_type == "temporal_memory" and history_replay else None
        val_probs = predict_probabilities(model, validation, feature_names, device, model_type, history_frame=validation_history)
        val_labels = validation["label_binary"].to_numpy(dtype=int)
        clipped_val_probs = np.clip(val_probs, 1e-7, 1 - 1e-7)
        val_loss = float(
            loss_fn(
                torch.tensor(np.log(clipped_val_probs / (1 - clipped_val_probs)), dtype=torch.float32, device=device),
                torch.tensor(val_labels, dtype=torch.float32, device=device),
            ).item()
        )
        train_loss = float(np.mean(losses)) if losses else 0.0
        history.append({"epoch": epoch, "train_loss": train_loss, "validation_loss": val_loss})
        if val_loss < best_loss:
            best_loss = val_loss
            best_epoch = epoch
            stale = 0
            torch.save(model.state_dict(), output_dir / "best_checkpoint.pt")
        else:
            stale += 1
        if stale >= patience:
            break

    pd.DataFrame(history).to_csv(output_dir / "training_history.csv", index=False)
    return {
        "best_epoch": best_epoch,
        "best_validation_loss": best_loss,
        "epochs_ran": len(history),
        "training_time_seconds": round(time.time() - started, 3),
        "pos_weight": float(weight.item()),
    }
