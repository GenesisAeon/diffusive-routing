"""Tests for the diffusive-routing benchmark comparison."""

from diffusive_routing.benchmark import compare_vs_shortest_path
from diffusive_routing.network_graph import fat_tree


def test_compare_vs_shortest_path_runs():
    g = fat_tree(seed=7)
    result = compare_vs_shortest_path(g, n_packets=50, seed=7)
    assert "shortest_path_baseline" in result
    assert "diffusive_routing" in result
    assert result["shortest_path_baseline"]["total"] == 50
    assert result["diffusive_routing"]["total"] == 50
