# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.0] - 2026
### Added
- Initial implementation of `diffusive-routing` (GenesisAeon Package 30):
  entropic resistance field, Turing-style reaction-diffusion field update,
  diffusive shortest-path router, S_A/S_V entropy duality, per-link and
  network-wide CREP tensor, and an OSPF-style shortest-path benchmark.
- `DiffusiveRouting` Diamond Interface (`run_cycle`, `get_crep_state`,
  `get_utac_state`, `get_phase_events`, `to_zenodo_record`) and CLI
  (`run`, `compare-ospf`, `visualise`).
- Standardized release tooling: `.zenodo.json`, GitHub Actions release
  workflow (`.github/workflows/release.yml`), `RELEASE_GUIDE.md`,
  `CONTRIBUTING.md`, issue/PR templates.

### Changed
- Project metadata (`pyproject.toml`) normalized: version, license,
  authors, `requires-python`, and GenesisAeon-ecosystem dependency pins.
