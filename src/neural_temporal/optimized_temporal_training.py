from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from .evaluation import compute_metrics, select_threshold_from_validation
from .memory_batching import build_conflict_aware_microbatches, validate_microbatch_chronology
from .runtime_profiler import count_parameters
from .temporal_memory_profiler import build_profile
from .training import frame_to_tensors, pos_weight_from_train, predict_probabilities


def train_temporal_memory_optimized(
    model,
    train: pd.DataFrame,
    validation: pd.DataFrame,
    test: pd.DataFrame,
    feature_names: list[str],
    output_dir: str | Path,
    device: torch.device,
    mode: str = "event_by_event",
    epochs: int = 5,
    patience: int = 2,
    learning_rate: float = 0.001,
    weight_decay: float = 0.0001,
    max_batch_size: int = 256,
    history_replay: bool = True,
) -> dict[str, object]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    loss_fn = torch.nn.BCEWithLogitsLoss(pos_weight=pos_weight_from_train(train).to(device))
    microbatches = (
        build_conflict_aware_microbatches(train, max_batch_size=max_batch_size)
        if mode == "conflict_aware_microbatch"
        else [train.iloc[start : start + 1].copy() for start in range(len(train))]
    )
    microbatch_validation = validate_microbatch_chronology(train, microbatches)
    best_loss = float("inf")
    best_epoch = 0
    stale = 0
    history = []
    started = time.perf_counter()
    for epoch in range(1, epochs + 1):
        model.train()
        memory = model.initial_memory(device)
        losses = []
        for microbatch in microbatches:
            tensors = frame_to_tensors(microbatch, feature_names, device)
            optimizer.zero_grad()
            logits, memory = model.forward_sequence(tensors, memory.detach())
            loss = loss_fn(logits, tensors["labels"])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            losses.append(float(loss.item()))
        validation_history = train if history_replay else None
        val_probs = predict_probabilities(model, validation, feature_names, device, "temporal_memory", history_frame=validation_history)
        val_labels = validation["label_binary"].to_numpy(dtype=int)
        clipped = np.clip(val_probs, 1e-7, 1 - 1e-7)
        val_loss = float(
            loss_fn(
                torch.tensor(np.log(clipped / (1 - clipped)), dtype=torch.float32, device=device),
                torch.tensor(val_labels, dtype=torch.float32, device=device),
            ).item()
        )
        history.append({"epoch": epoch, "train_loss": float(np.mean(losses)), "validation_loss": val_loss})
        if val_loss < best_loss:
            best_epoch = epoch
            best_loss = val_loss
            stale = 0
            torch.save(model.state_dict(), output_dir / "best_checkpoint.pt")
        else:
            stale += 1
        if stale >= patience:
            break
    training_seconds = round(time.perf_counter() - started, 3)
    pd.DataFrame(history).to_csv(output_dir / "training_history.csv", index=False)

    validation_started = time.perf_counter()
    validation_history = train if history_replay else None
    validation_probs = predict_probabilities(model, validation, feature_names, device, "temporal_memory", history_frame=validation_history)
    validation_seconds = round(time.perf_counter() - validation_started, 3)
    threshold = select_threshold_from_validation(validation["label_binary"].to_numpy(dtype=int), validation_probs)
    validation_metrics = compute_metrics(validation["label_binary"].to_numpy(dtype=int), validation_probs, threshold["threshold"])

    test_started = time.perf_counter()
    test_history = pd.concat([train, validation], ignore_index=True) if history_replay else None
    test_probs = predict_probabilities(model, test, feature_names, device, "temporal_memory", history_frame=test_history)
    test_seconds = round(time.perf_counter() - test_started, 3)
    test_metrics = compute_metrics(test["label_binary"].to_numpy(dtype=int), test_probs, threshold["threshold"])

    profile = build_profile(
        mode=mode,
        train_events=len(train),
        training_seconds=training_seconds,
        validation_seconds=validation_seconds,
        test_seconds=test_seconds,
        parameter_count=count_parameters(model),
        memory_update_seconds=None,
        message_compute_seconds=None,
        prediction_seconds=None,
    )
    return {
        "mode": mode,
        "epochs_completed": len(history),
        "best_epoch": best_epoch,
        "validation_threshold": threshold["threshold"],
        "validation_f1": validation_metrics["f1"],
        "validation_pr_auc": validation_metrics["pr_auc"],
        "test_f1": test_metrics["f1"],
        "test_pr_auc": test_metrics["pr_auc"],
        "test_accuracy": test_metrics["accuracy"],
        "runtime_profile": profile,
        "microbatch_validation": microbatch_validation,
    }
