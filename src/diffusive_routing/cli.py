"""diffusive-routing CLI -- run, compare-ospf, visualise."""

from __future__ import annotations

import json
from typing import Annotated

import networkx as nx
import typer
from rich.console import Console

from .benchmark import compare_vs_shortest_path
from .network_graph import fat_tree, random_topology
from .system import DiffusiveRouting

app = typer.Typer(
    name="diffusive-routing",
    help="Entropy-minimizing network routing (GenesisAeon Package 30).",
    add_completion=True,
)
console = Console()


def _build_topology(topology: str) -> nx.Graph:
    if topology == "datacenter-fat-tree":
        return fat_tree()
    return random_topology()


@app.command()
def run(
    topology: Annotated[str, typer.Option(help="Topology: datacenter-fat-tree | random")] = (
        "datacenter-fat-tree"
    ),
    packets: Annotated[int, typer.Option(help="Packets to route per cycle")] = 1000,
    cycles: Annotated[int, typer.Option(help="Number of simulation cycles")] = 1,
) -> None:
    """Run a diffusive-routing simulation cycle and print the resulting state."""
    system = DiffusiveRouting(g=_build_topology(topology))
    results = [system.run_cycle(n_packets=packets) for _ in range(cycles)]
    console.print_json(json.dumps({"cycles": results, "crep_state": system.get_crep_state()}))


@app.command(name="compare-ospf")
def compare_ospf(
    topology: Annotated[str, typer.Option(help="Topology: datacenter-fat-tree | random")] = (
        "datacenter-fat-tree"
    ),
    packets: Annotated[int, typer.Option(help="Number of packets to simulate")] = 200,
) -> None:
    """Compare diffusive routing against a static shortest-path (OSPF-like) baseline."""
    g = _build_topology(topology)
    result = compare_vs_shortest_path(g, n_packets=packets)
    console.print_json(json.dumps(result))


@app.command()
def visualise(
    topology: Annotated[str, typer.Option(help="Topology: datacenter-fat-tree | random")] = (
        "datacenter-fat-tree"
    ),
    save_path: Annotated[str | None, typer.Option(help="Path to save the figure")] = None,
) -> None:
    """Visualise the current entropic resistance field."""
    system = DiffusiveRouting(g=_build_topology(topology))
    system.run_cycle(n_packets=200)
    system.visualise_resistance_field(save_path=save_path)
    suffix = f" and saved to {save_path}" if save_path else ""
    console.print(f"[green]Resistance field plotted{suffix}.[/green]")


if __name__ == "__main__":
    app()
