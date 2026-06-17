"""Turing-style reaction-diffusion update for the resistance field.

  d(rho_ij)/dt = D * laplacian(rho_ij) - k * Gamma_ij * rho_ij + f(load_ij)
"""

from __future__ import annotations

import networkx as nx

from .constants import DECAY_RATE, DIFFUSION_COEFFICIENT
from .entropy_field import EntropicResistanceField


def diffuse_resistance(
    g: nx.Graph,
    field: EntropicResistanceField,
    dt: float = 1.0,
    diffusion_coeff: float = DIFFUSION_COEFFICIENT,
    decay_rate: float = DECAY_RATE,
) -> None:
    """Evolve the resistance field one timestep via reaction-diffusion on the graph."""
    new_resistance: dict[tuple[object, object], float] = {}
    for u, v in g.edges():
        rho_uv = field.get(u, v)

        # Discrete graph-Laplacian term: average resistance of neighbouring edges.
        neighbour_edges = [(u, w) for w in g.neighbors(u) if w != v] + [
            (v, w) for w in g.neighbors(v) if w != u
        ]
        if neighbour_edges:
            neighbour_mean = sum(field.get(a, b) for a, b in neighbour_edges) / len(neighbour_edges)
        else:
            neighbour_mean = rho_uv
        laplacian = neighbour_mean - rho_uv

        load = g.edges[u, v].get("utilization", 0.0) / max(g.edges[u, v].get("capacity", 1.0), 1e-9)
        forcing = 0.1 * load

        d_rho = diffusion_coeff * laplacian - decay_rate * rho_uv + forcing
        new_resistance[(u, v)] = max(1e-6, rho_uv + dt * d_rho)

    field.resistance.update(new_resistance)
