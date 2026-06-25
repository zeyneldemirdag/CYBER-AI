from __future__ import annotations

import torch
from torch import nn


class MessageFunction(nn.Module):
    def __init__(self, input_dim: int, memory_dim: int, hidden_dim: int = 64) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, memory_dim),
            nn.Tanh(),
        )

    def forward(self, message_input: torch.Tensor) -> torch.Tensor:
        return self.net(message_input)
