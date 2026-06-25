from __future__ import annotations


PROTOCOLS = {
    "standard_chronological": {
        "description": "Chronological split with scenario grouping; entity overlap allowed and reported.",
        "split_strategy": "scenario_aware_chronological",
        "entity_reuse_policy": "separated_entities",
        "scenario_family_distribution": "balanced",
        "expected_difficulty": "medium",
        "limitations": "Synthetic templates may remain learnable.",
    },
    "shared_entity_chronological": {
        "description": "Same users/IPs/hosts appear in both normal and suspicious classes.",
        "split_strategy": "scenario_aware_chronological",
        "entity_reuse_policy": "shared_entities",
        "scenario_family_distribution": "balanced",
        "expected_difficulty": "hard",
        "limitations": "Still synthetic and template-driven.",
    },
    "unseen_entity_test": {
        "description": "Test split contains entities not observed during training.",
        "split_strategy": "scenario_aware_chronological_unseen_test",
        "entity_reuse_policy": "unseen_test_entities",
        "scenario_family_distribution": "balanced",
        "expected_difficulty": "hardest",
        "limitations": "Unseen entities are deterministic synthetic identities.",
    },
    "hard_negative_focus": {
        "description": "Test split enriched with benign and suspicious lookalikes.",
        "split_strategy": "scenario_aware_chronological",
        "entity_reuse_policy": "shared_entities",
        "scenario_family_distribution": "hard_negative_enriched",
        "expected_difficulty": "hard",
        "limitations": "Lookalikes are generated from fixed templates.",
    },
    "scenario_family_holdout": {
        "description": "Scenario families are held out from training when feasible.",
        "split_strategy": "family_holdout",
        "entity_reuse_policy": "shared_entities",
        "scenario_family_distribution": "holdout",
        "expected_difficulty": "hard",
        "limitations": "Small scale may not support complete family holdout.",
    },
}


def get_protocol(name: str) -> dict[str, str]:
    if name not in PROTOCOLS:
        raise ValueError(f"Unsupported protocol: {name}")
    return {"name": name, **PROTOCOLS[name]}
