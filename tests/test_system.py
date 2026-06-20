"""Tests for the DiffusiveRouting Diamond interface."""

from diffusive_routing import DiffusiveRouting
from diffusive_routing.network_graph import fat_tree, random_topology


def test_run_cycle_returns_stats():
    system = DiffusiveRouting(g=fat_tree(seed=1), seed=1)
    result = system.run_cycle(n_packets=50)
    assert result["total_packets"] == 50
    assert 0.0 <= result["throughput"] <= 1.0


def test_crep_state_shape():
    system = DiffusiveRouting(g=random_topology(n_nodes=20, seed=1), seed=1)
    system.run_cycle(n_packets=50)
    state = system.get_crep_state()
    for key in ("C", "R", "E", "P", "Gamma"):
        assert key in state
        assert 0.0 <= state[key] <= 1.0


def test_utac_state_shape():
    system = DiffusiveRouting(g=fat_tree(seed=2), seed=2)
    system.run_cycle(n_packets=50)
    state = system.get_utac_state()
    assert "H" in state and "H_star" in state and "K_eff" in state


def test_phase_events_is_list():
    system = DiffusiveRouting(g=fat_tree(seed=3), seed=3)
    system.run_cycle(n_packets=200)
    assert isinstance(system.get_phase_events(), list)


def test_to_zenodo_record():
    system = DiffusiveRouting(g=fat_tree(seed=4), seed=4)
    system.run_cycle(n_packets=10)
    record = system.to_zenodo_record()
    assert record["package_id"] == "P30"
    assert record["domain"] == "network-science"


def test_route_packet_between_connected_nodes():
    system = DiffusiveRouting(g=fat_tree(seed=5), seed=5)
    nodes = list(system.g.nodes())
    result = system.route_packet(nodes[0], nodes[1], payload=b"hello")
    assert "delivered" in result
    assert "path" in result
