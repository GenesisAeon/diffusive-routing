"""S_A / S_V entropy duality: action entropy of paths vs. volume entropy of nodes."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any

import networkx as nx

from .entropy_field import EntropicResistanceField


def action_entropy(path: list[Any], field: EntropicResistanceField) -> float:
    """S_A(path) = sum of entropic resistance along the path (routing cost)."""
    return sum(field.get(path[i], path[i + 1]) for i in range(len(path) - 1))


def volume_entropy(g: nx.Graph, node: Any, traffic_counts: Counter[tuple[Any, Any]]) -> float:
    """S_V(node) = Shannon entropy of the traffic distribution incident on node."""
    neighbours = list(g.neighbors(node))
    if not neighbours:
        return 0.0
    counts = [
        traffic_counts.get((node, n), 0) + traffic_counts.get((n, node), 0) for n in neighbours
    ]
    total = sum(counts)
    if total == 0:
        return 0.0
    probs = [c / total for c in counts if c > 0]
    return -sum(p * math.log(p) for p in probs)


class SAVDuality:
    """Tracks S_A (action entropy) and S_V (volume entropy) for routing decisions."""

    def __init__(self) -> None:
        self.traffic_counts: Counter[tuple[Any, Any]] = Counter()

    def record_path(self, path: list[Any]) -> None:
        for i in range(len(path) - 1):
            self.traffic_counts[(path[i], path[i + 1])] += 1

    def score_path(self, g: nx.Graph, path: list[Any], field: EntropicResistanceField) -> float:
        """L_net = -S_A + S_V_destination -- higher is better (analogous to a Lagrangian)."""
        s_a = action_entropy(path, field)
        s_v = volume_entropy(g, path[-1], self.traffic_counts)
        return -s_a + s_v
