from __future__ import annotations

import torch
from torch import nn


class GRUMemoryUpdater(nn.Module):
    def __init__(self, memory_dim: int) -> None:
        super().__init__()
        self.gru = nn.GRUCell(memory_dim, memory_dim)

    def forward(self, current_memory: torch.Tensor, message: torch.Tensor) -> torch.Tensor:
        return self.gru(message, current_memory)
