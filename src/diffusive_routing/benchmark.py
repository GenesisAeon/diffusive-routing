"""Benchmark diffusive routing against a static shortest-path baseline."""

from __future__ import annotations

import random
from typing import Any

import networkx as nx

from .entropy_field import EntropicResistanceField
from .packet import Packet
from .router import DiffusiveRouter


def shortest_path_baseline(g: nx.Graph, packets: list[tuple[Any, Any]]) -> dict[str, float]:
    """Route the same (src, dst) pairs using plain hop-count shortest path."""
    delivered = 0
    total_hops = 0
    for src, dst in packets:
        try:
            path = nx.shortest_path(g, src, dst)
            delivered += 1
            total_hops += len(path) - 1
        except nx.NetworkXNoPath:
            continue
    return {
        "delivered": delivered,
        "total": len(packets),
        "throughput": delivered / len(packets) if packets else 0.0,
        "mean_hops": total_hops / delivered if delivered else 0.0,
    }


def diffusive_routing_run(
    g: nx.Graph, field: EntropicResistanceField, packets: list[tuple[Any, Any]]
) -> dict[str, float]:
    router = DiffusiveRouter(g, field)
    delivered = 0
    total_resistance = 0.0
    for src, dst in packets:
        pkt = Packet(src=src, dst=dst)
        router.route(pkt)
        if pkt.delivered:
            delivered += 1
            total_resistance += pkt.total_resistance
    return {
        "delivered": delivered,
        "total": len(packets),
        "throughput": delivered / len(packets) if packets else 0.0,
        "mean_resistance": total_resistance / delivered if delivered else 0.0,
    }


def compare_vs_shortest_path(
    g: nx.Graph, n_packets: int = 200, seed: int | None = 42
) -> dict[str, dict[str, float]]:
    """Generate random (src, dst) pairs and compare diffusive routing vs. shortest path."""
    rng = random.Random(seed)
    nodes = list(g.nodes())
    packets = [tuple(rng.sample(nodes, 2)) for _ in range(n_packets)]

    field = EntropicResistanceField()
    field.update(g, {})

    baseline = shortest_path_baseline(g.copy(), packets)
    diffusive = diffusive_routing_run(g.copy(), field, packets)

    return {"shortest_path_baseline": baseline, "diffusive_routing": diffusive}
