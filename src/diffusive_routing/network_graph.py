"""Network topology layer built on top of NetworkX."""

from __future__ import annotations

import random

import networkx as nx


def fat_tree(k: int = 4, seed: int | None = 42) -> nx.Graph:
    """Build a k-ary fat-tree-like datacenter topology (simplified 2-layer)."""
    rng = random.Random(seed)
    g = nx.Graph()
    core = [f"core{i}" for i in range(k)]
    agg = [f"agg{i}" for i in range(k * 2)]
    edge = [f"edge{i}" for i in range(k * 4)]
    g.add_nodes_from(core + agg + edge)

    for a in agg:
        for c in rng.sample(core, k=min(2, len(core))):
            g.add_edge(a, c, capacity=10.0, utilization=0.0)
    for e in edge:
        for a in rng.sample(agg, k=min(2, len(agg))):
            g.add_edge(e, a, capacity=5.0, utilization=0.0)
    return g


def random_topology(n_nodes: int = 30, edge_prob: float = 0.15, seed: int | None = 42) -> nx.Graph:
    """Build an Erdos-Renyi random topology with capacity/utilization edge attrs."""
    g = nx.erdos_renyi_graph(n_nodes, edge_prob, seed=seed)
    rng = random.Random(seed)
    for u, v in g.edges():
        g.edges[u, v]["capacity"] = rng.uniform(1.0, 10.0)
        g.edges[u, v]["utilization"] = 0.0
    return g
