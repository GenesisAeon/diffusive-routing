"""Calibration constants for the diffusive-routing UTAC/CREP model (Package 30)."""

# CREP coupling constant shared across the GenesisAeon ecosystem.
SIGMA = 2.2

# Target efficiency setpoint: optimal_throughput / max_throughput.
ETA_ROUTING = 0.75

# Gamma_routing = arctanh(eta_routing) / sigma ~= 0.443
GAMMA_ROUTING_TARGET = 0.443

# Default entropic-resistance field parameters.
BASELINE_RESISTANCE = 1.0
ROUTING_INTERVAL_MS = 100
DIFFUSION_COEFFICIENT = 0.10
DECAY_RATE = 0.05

BENCHMARK_TARGETS: dict[str, tuple[float, float]] = {
    "throughput_vs_ospf_ratio": (1.20, 0.10),
    "latency_vs_shortest_path": (1.05, 0.05),
    "gamma_routing": (0.443, 0.030),
    "congestion_events_per_hour": (2.0, 1.0),
    "load_balance_gini": (0.15, 0.05),
    "adaptation_time_ms": (100, 50),
}
