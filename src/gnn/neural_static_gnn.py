try:
    from gnn.dependency_check import check_gnn_dependencies
except ModuleNotFoundError:
    from dependency_check import check_gnn_dependencies


def has_neural_gnn_backend() -> bool:
    return bool(check_gnn_dependencies()["gnn_backend_available"])


def build_simple_gcn_model(input_dim: int, hidden_dim: int, output_dim: int):
    _ensure_backend()
    import torch.nn.functional as F
    from torch import nn
    from torch_geometric.nn import GCNConv

    class SimpleGCN(nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = GCNConv(input_dim, hidden_dim)
            self.conv2 = GCNConv(hidden_dim, output_dim)

        def forward(self, x, edge_index):
            x = self.conv1(x, edge_index)
            x = F.relu(x)
            return self.conv2(x, edge_index)

    return SimpleGCN()


def build_simple_graphsage_model(input_dim: int, hidden_dim: int, output_dim: int):
    _ensure_backend()
    import torch.nn.functional as F
    from torch import nn
    from torch_geometric.nn import SAGEConv

    class SimpleGraphSAGE(nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = SAGEConv(input_dim, hidden_dim)
            self.conv2 = SAGEConv(hidden_dim, output_dim)

        def forward(self, x, edge_index):
            x = self.conv1(x, edge_index)
            x = F.relu(x)
            return self.conv2(x, edge_index)

    return SimpleGraphSAGE()


def _ensure_backend() -> None:
    status = check_gnn_dependencies()
    if not status["gnn_backend_available"]:
        raise RuntimeError(status["message"])
