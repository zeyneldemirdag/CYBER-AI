from __future__ import annotations

import torch
from torch import nn


class SimpleTimeEncoding(nn.Module):
    """Small deterministic time feature projection, not a TGAT time encoder."""

    def __init__(self, output_dim: int = 8) -> None:
        super().__init__()
        self.projection = nn.Linear(3, output_dim)

    def forward(self, delta_src: torch.Tensor, delta_dst: torch.Tensor, timestamp_numeric: torch.Tensor) -> torch.Tensor:
        scale = 3600.0
        features = torch.stack(
            [
                torch.log1p(torch.clamp(delta_src.float(), min=0.0)) / scale,
                torch.log1p(torch.clamp(delta_dst.float(), min=0.0)) / scale,
                (timestamp_numeric.float() % 86400.0) / 86400.0,
            ],
            dim=-1,
        )
        return torch.tanh(self.projection(features))
