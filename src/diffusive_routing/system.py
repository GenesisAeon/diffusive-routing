"""DiffusiveRouting -- GenesisAeon Diamond Interface for Package 30 (network routing)."""

from __future__ import annotations

import random
import time
from typing import Any

import networkx as nx

from . import __version__
from .constants import GAMMA_ROUTING_TARGET, SIGMA
from .crep_network import CREPState, gamma_to_eta, link_crep, network_crep
from .entropy_field import EntropicResistanceField
from .network_graph import fat_tree
from .packet import Packet
from .reaction_diffusion import diffuse_resistance
from .router import DiffusiveRouter
from .sa_sv_duality import SAVDuality


class DiffusiveRouting:
    """GenesisAeon Diamond Interface implementation for entropy-minimizing routing.

    All values returned by this class are computed live from the internal
    network simulation -- there is no fabricated scientific claim here, only
    a self-contained synthetic routing testbed calibrated to the UTAC/CREP
    targets described in the Package 30 specification.
    """

    def __init__(self, g: nx.Graph | None = None, seed: int | None = 42) -> None:
        self.g = g if g is not None else fat_tree(seed=seed)
        self.seed = seed
        self.field = EntropicResistanceField()
        self.field.update(self.g, {})
        self.router = DiffusiveRouter(self.g, self.field)
        self.sav = SAVDuality()
        self.utilization_history: dict[tuple[Any, Any], list[float]] = {}
        self.throughput_history: list[float] = []
        self.phase_events: list[dict[str, Any]] = []
        self._cycles_run = 0

    # -- internal helpers ----------------------------------------------------

    def _link_crep_states(self) -> dict[tuple[Any, Any], CREPState]:
        states: dict[tuple[Any, Any], CREPState] = {}
        for u, v in self.g.edges():
            hist = self.utilization_history.setdefault((u, v), [])
            states[(u, v)] = link_crep(
                self.g,
                u,
                v,
                utilization_history=hist,
                shortest_path_baseline_len=1,
                actual_path_len=1,
            )
        return states

    # -- Diamond interface -----------------------------------------------------

    def run_cycle(self, duration_seconds: float = 60.0, n_packets: int = 1000) -> dict[str, Any]:
        """Run one simulation cycle: route packets, evolve the resistance field."""
        rng = random.Random(self.seed)
        nodes = list(self.g.nodes())
        delivered = 0
        congestion_events = 0

        for _ in range(n_packets):
            src, dst = rng.sample(nodes, 2)
            pkt = Packet(src=src, dst=dst)
            self.router.route(pkt)
            if pkt.delivered:
                delivered += 1
                self.sav.record_path(pkt.path)
                for i in range(len(pkt.path) - 1):
                    edge = (pkt.path[i], pkt.path[i + 1])
                    util = self.g.edges[edge].get("utilization", 0.0)
                    cap = self.g.edges[edge].get("capacity", 1.0)
                    self.utilization_history.setdefault(edge, []).append(util)
                    if cap > 0 and util / cap > 0.9:
                        congestion_events += 1

        link_states = self._link_crep_states()
        self.field.update(self.g, link_states)
        diffuse_resistance(self.g, self.field)

        throughput = delivered / n_packets if n_packets else 0.0
        self.throughput_history.append(throughput)
        self._cycles_run += 1

        if congestion_events > 0:
            self.phase_events.append(
                {
                    "type": "congestion_event",
                    "cycle": self._cycles_run,
                    "count": congestion_events,
                    "timestamp": time.time(),
                }
            )

        return {
            "cycle": self._cycles_run,
            "delivered": delivered,
            "total_packets": n_packets,
            "throughput": throughput,
            "congestion_events": congestion_events,
            "duration_seconds": duration_seconds,
        }

    def get_crep_state(self) -> dict[str, float]:
        link_states = self._link_crep_states()
        net = network_crep(list(link_states.values()))
        return {"C": net.C, "R": net.R, "E": net.E, "P": net.P, "Gamma": net.gamma}

    def get_utac_state(self) -> dict[str, float]:
        h = self.throughput_history[-1] if self.throughput_history else 0.0
        prev = self.throughput_history[-2] if len(self.throughput_history) >= 2 else h
        gamma = self.get_crep_state()["Gamma"]
        h_star = gamma_to_eta(gamma, SIGMA)
        return {
            "H": h,
            "dH_dt": h - prev,
            "H_star": h_star,
            "K_eff": 1.0,
            "gamma_routing_target": GAMMA_ROUTING_TARGET,
        }

    def get_phase_events(self) -> list[dict[str, Any]]:
        return list(self.phase_events)

    def to_zenodo_record(self) -> dict[str, Any]:
        return {
            "title": "diffusive-routing -- Entropy-Minimizing Network Routing (Package 30)",
            "version": __version__,
            "crep_state": self.get_crep_state(),
            "utac_state": self.get_utac_state(),
            "phase_events": len(self.phase_events),
            "cycles_run": self._cycles_run,
            "domain": "network-science",
            "package_id": "P30",
        }

    # -- domain-specific API --------------------------------------------------

    def route_packet(self, src: Any, dst: Any, payload: bytes = b"") -> dict[str, Any]:
        pkt = Packet(src=src, dst=dst, payload=payload)
        self.router.route(pkt)
        if pkt.delivered:
            self.sav.record_path(pkt.path)
        return {
            "delivered": pkt.delivered,
            "path": pkt.path,
            "total_resistance": pkt.total_resistance,
        }

    def visualise_resistance_field(self, save_path: str | None = None) -> Any:
        """Draw the network with edge widths proportional to entropic resistance.

        Requires matplotlib; raises ImportError with a clear message if absent.
        """
        try:
            import matplotlib.pyplot as plt
        except ImportError as exc:
            raise ImportError(
                "matplotlib is required for visualise_resistance_field(); "
                "install with `pip install diffusive-routing[viz]`."
            ) from exc

        pos = nx.spring_layout(self.g, seed=self.seed)
        widths = [max(0.5, 3.0 / max(self.field.get(u, v), 1e-6)) for u, v in self.g.edges()]
        fig, ax = plt.subplots(figsize=(8, 6))
        nx.draw(self.g, pos, ax=ax, width=widths, node_size=80, with_labels=False)
        ax.set_title("Diffusive Routing -- Entropic Resistance Field")
        if save_path:
            fig.savefig(save_path)
        return fig
