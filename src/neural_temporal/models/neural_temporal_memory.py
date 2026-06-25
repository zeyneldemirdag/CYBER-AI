from __future__ import annotations

import torch
from torch import nn

from .memory_updater import GRUMemoryUpdater
from .message_function import MessageFunction
from .time_encoding import SimpleTimeEncoding


class NeuralTemporalMemoryBaseline(nn.Module):
    """PyTorch neural temporal memory baseline. This is not a full TGN/TGAT implementation."""

    def __init__(
        self,
        input_dim: int,
        num_nodes: int,
        num_edge_types: int,
        memory_dim: int = 64,
        embedding_dim: int = 32,
        hidden_dim: int = 64,
        dropout: float = 0.2,
        use_time_encoding: bool = True,
        use_edge_type_embedding: bool = True,
        update_memory: bool = True,
        use_node_memory: bool = True,
        cold_start_strategy: str = "zero_memory",
        use_type_aware_initial_memory: bool = False,
        use_feature_based_initial_memory: bool = False,
        unknown_node_memory: torch.Tensor | None = None,
        reset_unseen_memory_policy: str = "never",
        freeze_initial_memory: bool = False,
        allow_memory_update_for_unseen_nodes: bool = True,
    ) -> None:
        super().__init__()
        self.num_nodes = num_nodes
        self.memory_dim = memory_dim
        self.embedding_dim = embedding_dim
        self.use_time_encoding = use_time_encoding
        self.use_edge_type_embedding = use_edge_type_embedding
        self.update_memory = update_memory
        self.use_node_memory = use_node_memory
        self.cold_start_strategy = cold_start_strategy
        self.use_type_aware_initial_memory = use_type_aware_initial_memory
        self.use_feature_based_initial_memory = use_feature_based_initial_memory
        self.reset_unseen_memory_policy = reset_unseen_memory_policy
        self.freeze_initial_memory = freeze_initial_memory
        self.allow_memory_update_for_unseen_nodes = allow_memory_update_for_unseen_nodes
        if unknown_node_memory is not None:
            self.register_buffer("unknown_node_memory", unknown_node_memory.float().view(1, -1))
        else:
            self.unknown_node_memory = None
        self.edge_type_embedding = nn.Embedding(num_edge_types, embedding_dim)
        self.time_encoding = SimpleTimeEncoding(output_dim=embedding_dim)
        message_input_dim = memory_dim * 2 + embedding_dim * 2 + input_dim
        self.message_function = MessageFunction(message_input_dim, memory_dim, hidden_dim)
        self.memory_updater = GRUMemoryUpdater(memory_dim)
        classifier_input = memory_dim * 2 + embedding_dim * 2 + input_dim
        self.classifier = nn.Sequential(
            nn.Linear(classifier_input, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
        )

    def initial_memory(self, device: torch.device) -> torch.Tensor:
        return torch.zeros(self.num_nodes, self.memory_dim, device=device)

    def read_pre_event_memory(
        self,
        memory: torch.Tensor,
        src_node_index: torch.Tensor,
        dst_node_index: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        if not self.use_node_memory:
            empty = torch.zeros(src_node_index.shape[0], self.memory_dim, device=memory.device)
            return empty, empty.clone()
        return memory[src_node_index], memory[dst_node_index]

    def predict_from_memory(
        self,
        features: torch.Tensor,
        src_memory: torch.Tensor,
        dst_memory: torch.Tensor,
        edge_type_index: torch.Tensor,
        delta_src: torch.Tensor,
        delta_dst: torch.Tensor,
        timestamp_numeric: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        if self.use_edge_type_embedding:
            edge_emb = self.edge_type_embedding(edge_type_index)
        else:
            edge_emb = torch.zeros(features.shape[0], self.embedding_dim, device=features.device)
        if self.use_time_encoding:
            time_emb = self.time_encoding(delta_src, delta_dst, timestamp_numeric)
        else:
            time_emb = torch.zeros(features.shape[0], self.embedding_dim, device=features.device)
        model_input = torch.cat([features, src_memory, dst_memory, edge_emb, time_emb], dim=-1)
        logits = self.classifier(model_input).squeeze(-1)
        message = self.message_function(model_input)
        return logits, message

    def update_memory_after_prediction(
        self,
        memory: torch.Tensor,
        src_node_index: torch.Tensor,
        dst_node_index: torch.Tensor,
        message: torch.Tensor,
    ) -> torch.Tensor:
        if not self.update_memory or not self.use_node_memory:
            return memory
        updated = memory.clone()
        updated_src = self.memory_updater(memory[src_node_index], message)
        updated_dst = self.memory_updater(memory[dst_node_index], message)
        updated[src_node_index] = updated_src
        updated[dst_node_index] = updated_dst
        return updated

    def forward_sequence(self, batch: dict[str, torch.Tensor], memory: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        logits = []
        current_memory = memory
        for idx in range(batch["features"].shape[0]):
            src = batch["src_node_index"][idx : idx + 1]
            dst = batch["dst_node_index"][idx : idx + 1]
            src_memory, dst_memory = self.read_pre_event_memory(current_memory, src, dst)
            logit, message = self.predict_from_memory(
                batch["features"][idx : idx + 1],
                src_memory,
                dst_memory,
                batch["edge_type_index"][idx : idx + 1],
                batch["delta_src"][idx : idx + 1],
                batch["delta_dst"][idx : idx + 1],
                batch["timestamp_numeric"][idx : idx + 1],
            )
            logits.append(logit)
            current_memory = self.update_memory_after_prediction(current_memory, src, dst, message)
        return torch.cat(logits), current_memory
