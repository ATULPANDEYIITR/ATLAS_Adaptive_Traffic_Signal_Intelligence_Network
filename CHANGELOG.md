# Changelog

All notable project changes are recorded here.

## [1.0.0] - 2026-12-22

- Delivered a validated, seeded Python simulation for a four-approach intersection.
- Added demand-responsive NS/EW signal phases with minimum/maximum green and explicit yellow/all-red clearance intervals.
- Added JSON scenario input, CLI result output, vehicle-conservation checks, and deterministic replay.
- Added per-approach arrival, service, waiting, delay, and peak-queue metrics.
- Added an auditable signal-state event timeline with transition reason codes and accurate completed-switch accounting.
- Corrected peak queue measurement to sample demand before vehicle departures.
- Added a C++17 phase-selection reference, invalid-input checks, and CTest coverage.
- Added Python unit and integration tests, GitHub Actions CI, CodeQL scanning, Dependabot updates, architecture/algorithm/deployment documentation, and release automation.
