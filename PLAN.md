# ATLAS implementation plan

## Project scope

ATLAS is a reproducible, local-first adaptive traffic-signal simulation and reference implementation. It models a four-approach intersection with two mutually exclusive green phases (north/south and east/west), demand-aware phase selection, configurable minimum/maximum green times, yellow clearance, and all-red clearance. The project is a research and engineering demonstrator, not a certified controller for deployment on public roads.

## Definition of done

- [ ] A validated scenario model rejects malformed directions, non-finite or negative traffic rates, invalid timings, and unsupported input.
- [ ] A deterministic simulation accepts a seed and reports arrivals, served vehicles, remaining queues, delay, and signal transitions.
- [ ] Signal transitions always follow green → yellow → all-red → opposing green; conflicting green phases are never active together.
- [ ] The controller respects minimum green, maximum green, yellow, and all-red durations.
- [ ] A command-line interface supports a built-in example and JSON scenario input/output with useful error messages and non-zero failure exits.
- [ ] A C++17 command-line reference implements and tests the same demand-based phase-selection rule.
- [ ] Unit and integration tests cover validation, reproducibility, queue conservation, controller timing, and CLI behavior.
- [ ] CMake builds the C++ targets and CTest runs the C++ tests.
- [ ] GitHub Actions runs Python tests, C++ build/tests, and basic command-line smoke tests.
- [ ] README, architecture/algorithm/deployment documentation, example scenario, changelog, progress log, environment example, and ignore rules are complete.
- [ ] A clean local workspace can build, test, and run the documented workflows without third-party runtime dependencies.
- [ ] CI is checked on the final commit; a release is tagged only after successful verification.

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
