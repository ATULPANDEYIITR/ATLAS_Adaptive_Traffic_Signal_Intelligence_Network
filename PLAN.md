# ATLAS implementation plan

## Project scope

ATLAS is a reproducible, local-first adaptive traffic-signal simulation and reference implementation. It models a four-approach intersection with two mutually exclusive green phases (north/south and east/west), demand-aware phase selection, configurable minimum/maximum green times, yellow clearance, and all-red clearance. The project is a research and engineering demonstrator, not a certified controller for deployment on public roads.

## Definition of done

- [x] A validated scenario model rejects malformed directions, non-finite or negative traffic rates, invalid timings, and unsupported input.
- [x] A deterministic simulation accepts a seed and reports arrivals, served vehicles, remaining queues, delay, and signal transitions.
- [x] Signal transitions always follow green → yellow → all-red → opposing green; conflicting green phases are never active together.
- [x] The controller respects minimum green, maximum green, yellow, and all-red durations.
- [x] A command-line interface supports a built-in example and JSON scenario input/output with useful error messages and non-zero failure exits.
- [x] A C++17 command-line reference implements and tests the same demand-based phase-selection rule.
- [x] Unit and integration tests cover validation, reproducibility, queue conservation, controller timing, and CLI behavior.
- [x] CMake builds the C++ targets and CTest runs the C++ tests.
- [x] GitHub Actions runs Python tests, C++ build/tests, and basic command-line smoke tests.
- [x] README, architecture/algorithm/deployment documentation, example scenario, changelog, progress log, environment example, and ignore rules are complete.
- [x] A clean isolated workspace builds, tests, and runs the documented workflows without third-party runtime dependencies.
- [x] GitHub Actions was checked on the completed implementation and documentation commit; all five jobs passed.
- [x] Per-approach metrics, auditable signal event trace, pre-service peak queue measurement, and completed-switch reason accounting are covered by tests.
- [x] C++ rejects invalid phase enum values and phase-name conversion inputs.
- [x] CodeQL scans Python and C++; Dependabot checks GitHub Actions dependencies.
- [x] Release automation creates an annotated backup tag at the exact original commit and an annotated semantic release tag only after CI and CodeQL pass for the exact main commit.

## Prioritized milestones

1. **Planning and baseline**: capture current repository state, confirm access, record baseline behavior, and define scope.
2. **Adaptive simulation**: implement validated Python domain models, controller state machine, deterministic traffic simulation, JSON configuration, CLI, and tests.
3. **C++ reference**: implement the equivalent phase-selection rule, argument validation, and CTest coverage.
4. **Quality automation**: add a dependency-light GitHub Actions workflow and repository hygiene.
5. **Documentation and release readiness**: document setup, operation, architecture, algorithm, limits, deployment considerations, changelog, and progress.
6. **Final verification**: perform clean-workspace build/test/run, inspect published commits and workflow status, and create a release tag only when all gates pass.

## Engineering decisions

- Python 3.10+ and the Python standard library are sufficient for the simulator; no package installation is required.
- C++17 and CMake 3.20+ are used for the independent phase-selection reference.
- The simulated intersection has four approaches (N, S, E, W) and two non-conflicting phases (NS and EW).
- Traffic arrivals use a seeded Poisson process. This makes runs reproducible for the same scenario and seed, while remaining an approximation of real traffic.
- Safety clearance intervals are explicit simulation states. No vehicle service occurs during yellow or all-red.
- The algorithm is intentionally transparent and deterministic apart from seeded arrivals. It is not presented as a trained AI model or production traffic-controller firmware.
- Hardware integration, live sensors, map routing, signal cabinet control, cloud services, and field deployment are out of scope because the repository has no existing integration contracts, credentials, or hardware specifications.

## Final verification constraints

- A fresh Git clone could not be completed because outbound DNS resolution for github.com is unavailable in the execution environment. The source was recreated in an isolated local workspace and verified there; GitHub Actions also checked out and tested the published repository.
- The connected GitHub actions do not expose direct tag or release creation. A restricted GitHub Actions workflow now creates the semantic tag and release only after CI and CodeQL both pass.
- No deployment target or hosted-service configuration existed. ATLAS is a local CLI simulator, so no live URL or production deployment applies.
