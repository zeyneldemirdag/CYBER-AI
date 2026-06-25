from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class ScaleConfig:
    name: str
    train_events: int
    validation_events: int
    test_events: int


@dataclass(frozen=True)
class AblationConfig:
    name: str
    use_time_encoding: bool = True
    use_edge_type_embedding: bool = True
    use_structural_features: bool = True
    update_memory: bool = True
    history_replay: bool = True
    use_node_memory: bool = True
    memory_dim: int = 64
    mask_node_identity: bool = False

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


SCALES: dict[str, ScaleConfig] = {
    "tiny": ScaleConfig("tiny", 2048, 512, 512),
    "small": ScaleConfig("small", 5000, 1000, 1000),
    "medium": ScaleConfig("medium", 10000, 2000, 2000),
    "large": ScaleConfig("large", 25000, 5000, 5000),
    "large_if_feasible": ScaleConfig("large_if_feasible", 25000, 5000, 5000),
}


ABLATIONS: dict[str, AblationConfig] = {
    "full_temporal_memory": AblationConfig("full_temporal_memory"),
    "no_time_encoding": AblationConfig("no_time_encoding", use_time_encoding=False),
    "no_edge_type_embedding": AblationConfig("no_edge_type_embedding", use_edge_type_embedding=False),
    "no_structural_features": AblationConfig("no_structural_features", use_structural_features=False),
    "reset_memory_per_split": AblationConfig("reset_memory_per_split", history_replay=False),
    "frozen_memory": AblationConfig("frozen_memory", update_memory=False),
    "no_node_memory": AblationConfig("no_node_memory", use_node_memory=False, update_memory=False),
    "reduced_memory_dim": AblationConfig("reduced_memory_dim", memory_dim=16),
    "increased_memory_dim": AblationConfig("increased_memory_dim", memory_dim=128),
}


DEFAULT_MODELS = ["mlp", "static_embedding", "temporal_memory"]
DEFAULT_SEEDS = [42, 52, 62]
DEFAULT_EPOCHS = 10
DEFAULT_PATIENCE = 3
STRUCTURAL_FEATURE_TOKENS = ("count", "degree", "frequency")


def parse_csv(value: str | list[str]) -> list[str]:
    if isinstance(value, list):
        return value
    return [item.strip() for item in str(value).split(",") if item.strip()]


def parse_int_csv(value: str | list[int]) -> list[int]:
    if isinstance(value, list):
        return [int(item) for item in value]
    return [int(item.strip()) for item in str(value).split(",") if item.strip()]


def selected_scales(names: str | list[str]) -> list[ScaleConfig]:
    return [SCALES[name] for name in parse_csv(names) if name in SCALES]


def selected_ablations(names: str | list[str]) -> list[AblationConfig]:
    return [ABLATIONS[name] for name in parse_csv(names) if name in ABLATIONS]


def build_experiment_matrix(models: list[str], scales: list[ScaleConfig], ablations: list[AblationConfig], seeds: list[int]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for seed in seeds:
        for model in models:
            for scale in scales:
                if model == "temporal_memory":
                    for ablation in ablations:
                        rows.append(
                            {
                                "experiment_id": f"{scale.name}__{model}__{ablation.name}__seed_{seed}",
                                "model_name": model,
                                "scale_name": scale.name,
                                "ablation_name": ablation.name,
                                "seed": seed,
                                "train_events": scale.train_events,
                                "validation_events": scale.validation_events,
                                "test_events": scale.test_events,
                                **ablation.to_dict(),
                            }
                        )
                else:
                    rows.append(
                        {
                            "experiment_id": f"{scale.name}__{model}__baseline__seed_{seed}",
                            "model_name": model,
                            "scale_name": scale.name,
                            "ablation_name": "baseline",
                            "seed": seed,
                            "train_events": scale.train_events,
                            "validation_events": scale.validation_events,
                            "test_events": scale.test_events,
                            **ABLATIONS["full_temporal_memory"].to_dict(),
                        }
                    )
    return rows


def filter_structural_features(feature_names: list[str], use_structural_features: bool) -> list[str]:
    if use_structural_features:
        return feature_names
    return [name for name in feature_names if not any(token in name for token in STRUCTURAL_FEATURE_TOKENS)]
