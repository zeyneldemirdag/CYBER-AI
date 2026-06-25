from __future__ import annotations

import torch
from torch import nn

from .time_encoding import SimpleTimeEncoding


class StaticEmbeddingBaseline(nn.Module):
    def __init__(
        self,
        input_dim: int,
        num_nodes: int,
        num_edge_types: int,
        embedding_dim: int = 32,
        hidden_dim: int = 64,
        dropout: float = 0.2,
    ) -> None:
        super().__init__()
        self.source_embedding = nn.Embedding(num_nodes, embedding_dim)
        self.destination_embedding = nn.Embedding(num_nodes, embedding_dim)
        self.edge_type_embedding = nn.Embedding(num_edge_types, embedding_dim)
        self.time_encoding = SimpleTimeEncoding(output_dim=embedding_dim)
        classifier_input = input_dim + embedding_dim * 4
        self.classifier = nn.Sequential(
            nn.Linear(classifier_input, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
        )

    def forward(
        self,
        features: torch.Tensor,
        src_node_index: torch.Tensor,
        dst_node_index: torch.Tensor,
        edge_type_index: torch.Tensor,
        delta_src: torch.Tensor,
        delta_dst: torch.Tensor,
        timestamp_numeric: torch.Tensor,
        **_: torch.Tensor,
    ) -> torch.Tensor:
        x = torch.cat(
            [
                features,
                self.source_embedding(src_node_index),
                self.destination_embedding(dst_node_index),
                self.edge_type_embedding(edge_type_index),
                self.time_encoding(delta_src, delta_dst, timestamp_numeric),
            ],
            dim=-1,
        )
        return self.classifier(x).squeeze(-1)
