"""Per-link and network-wide CREP tensor for diffusive-routing."""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

import networkx as nx

from .constants import SIGMA


def _permutation_entropy(values: list[float], order: int = 3) -> float:
    """Bandt-Pompe permutation entropy of a sequence, normalised to [0, 1]."""
    n = len(values)
    if n <= order:
        return 0.0
    patterns: Counter[tuple[int, ...]] = Counter()
    for i in range(n - order + 1):
        window = values[i : i + order]
        ranks = tuple(sorted(range(order), key=lambda k: window[k]))
        patterns[ranks] += 1
    total = sum(patterns.values())
    probs = [c / total for c in patterns.values()]
    h = -sum(p * math.log(p) for p in probs if p > 0)
    h_max = math.log(math.factorial(order))
    return h / h_max if h_max > 0 else 0.0


@dataclass
class CREPState:
    C: float
    R: float
    E: float
    P: float

    @property
    def gamma(self) -> float:
        """Geometric-mean CREP tensor, mapped through sigma."""
        c, r, e, p = (max(self.C, 1e-9), max(self.R, 1e-9), max(self.E, 1e-9), max(self.P, 1e-9))
        return float(min(1.0, (c * r * e * p) ** 0.25))


def link_crep(
    g: nx.Graph,
    u: object,
    v: object,
    utilization_history: list[float],
    shortest_path_baseline_len: int,
    actual_path_len: int,
) -> CREPState:
    """Compute the CREP state for a single network link (i, j)."""
    cap = g.edges[u, v].get("capacity", 1.0)
    util = g.edges[u, v].get("utilization", 0.0)

    # C: path coherence -- stability of utilization over recent history.
    if len(utilization_history) >= 2:
        mean = sum(utilization_history) / len(utilization_history)
        variance = sum((x - mean) ** 2 for x in utilization_history) / len(utilization_history)
        coherence = 1.0 / (1.0 + variance)
    else:
        coherence = 1.0

    # R: resonance between demand (utilization) and available capacity.
    resonance = 1.0 - abs(util / cap - 0.5) * 2 if cap > 0 else 0.0
    resonance = max(0.0, min(1.0, resonance))

    # E: emergent routing efficiency vs. shortest-path baseline.
    if actual_path_len > 0:
        emergence = min(1.0, shortest_path_baseline_len / actual_path_len)
    else:
        emergence = 0.0

    # P: entropy of path-length / utilization distribution (routing diversity).
    perm_entropy = _permutation_entropy(utilization_history or [util])

    return CREPState(C=coherence, R=resonance, E=emergence, P=perm_entropy)


def network_crep(states: list[CREPState]) -> CREPState:
    """Aggregate per-link CREP states into a single network-wide CREP state."""
    if not states:
        return CREPState(0.0, 0.0, 0.0, 0.0)
    n = len(states)
    return CREPState(
        C=sum(s.C for s in states) / n,
        R=sum(s.R for s in states) / n,
        E=sum(s.E for s in states) / n,
        P=sum(s.P for s in states) / n,
    )


def gamma_to_eta(gamma: float, sigma: float = SIGMA) -> float:
    """UTAC efficiency setpoint eta = tanh(sigma * gamma)."""
    return math.tanh(sigma * gamma)
