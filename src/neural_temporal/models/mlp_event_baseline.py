from __future__ import annotations

import torch
from torch import nn


class MLPEventBaseline(nn.Module):
    def __init__(self, input_dim: int, hidden_dim: int = 64, dropout: float = 0.2, num_layers: int = 2) -> None:
        super().__init__()
        layers: list[nn.Module] = []
        current = input_dim
        for _ in range(max(1, num_layers)):
            layers.extend([nn.Linear(current, hidden_dim), nn.ReLU(), nn.Dropout(dropout)])
            current = hidden_dim
        layers.append(nn.Linear(current, 1))
        self.net = nn.Sequential(*layers)

    def forward(self, features: torch.Tensor, **_: torch.Tensor) -> torch.Tensor:
        return self.net(features).squeeze(-1)
