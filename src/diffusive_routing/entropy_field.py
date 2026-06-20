"""Entropic resistance field over the network topology."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import networkx as nx

from .constants import BASELINE_RESISTANCE
from .crep_network import CREPState


@dataclass
class EntropicResistanceField:
    """Tracks entropic resistance rho_ij = baseline / (1 + Gamma_ij * C_ij) per link."""

    baseline: float = BASELINE_RESISTANCE
    resistance: dict[tuple[Any, Any], float] = field(default_factory=dict)

    def update(self, g: nx.Graph, link_crep_states: dict[tuple[Any, Any], CREPState]) -> None:
        """Recompute resistance for every edge from its current CREP state."""
        for u, v in g.edges():
            key = (u, v) if (u, v) in link_crep_states else (v, u)
            crep = link_crep_states.get(key)
            if crep is None:
                self.resistance[(u, v)] = self.baseline
                continue
            gamma = crep.gamma
            self.resistance[(u, v)] = self.baseline / (1.0 + gamma * crep.C)

    def get(self, u: Any, v: Any) -> float:
        return self.resistance.get((u, v), self.resistance.get((v, u), self.baseline))

    def apply_as_weights(self, g: nx.Graph) -> nx.Graph:
        """Return a copy of g with edge attribute 'resistance' set for routing."""
        h = g.copy()
        for u, v in h.edges():
            h.edges[u, v]["resistance"] = self.get(u, v)
        return h
