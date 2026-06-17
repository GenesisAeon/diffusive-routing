"""Diffusive routing engine -- routes packets along minimum entropic resistance paths."""

from __future__ import annotations

from typing import Any

import networkx as nx

from .entropy_field import EntropicResistanceField
from .packet import Packet


class DiffusiveRouter:
    """Routes packets via modified Dijkstra using entropic resistance as edge weight."""

    def __init__(self, g: nx.Graph, field: EntropicResistanceField) -> None:
        self.g = g
        self.field = field

    def find_path(self, src: Any, dst: Any) -> list[Any]:
        weighted = self.field.apply_as_weights(self.g)
        try:
            path: list[Any] = nx.shortest_path(weighted, src, dst, weight="resistance")
            return path
        except nx.NetworkXNoPath:
            return []

    def route(self, packet: Packet) -> Packet:
        path = self.find_path(packet.src, packet.dst)
        packet.path = path
        packet.delivered = len(path) >= 2
        if packet.delivered:
            packet.total_resistance = sum(
                self.field.get(path[i], path[i + 1]) for i in range(len(path) - 1)
            )
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                cap = self.g.edges[u, v].get("capacity", 1.0)
                self.g.edges[u, v]["utilization"] = min(
                    cap, self.g.edges[u, v].get("utilization", 0.0) + 1.0
                )
        return packet
