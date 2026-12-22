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
- [x] GitHub Actions has verified CI on the latest main commit across Python 3.10–3.13 and C++17.
- [x] Per-approach metrics, auditable signal event trace, pre-service peak queue measurement, and completed-switch reason accounting are covered by tests.
- [x] C++ rejects invalid phase enum values and phase-name conversion inputs.
- [x] CodeQL has successfully scanned Python and C++ on the latest main commit.
- [x] Dependabot is configured to check GitHub Actions dependencies monthly.
- [x] The annotated backup-before-agent tag points to the exact original starter commit.
- [x] The annotated v1.0.0 tag and GitHub release have been published after successful CI and CodeQL checks.
- [x] The original main branch remains intact with all changes committed through fast-forward updates.

## Prioritized milestones

1. **Planning and baseline**: capture current repository state, confirm access, record baseline behavior, and define scope.
2. **Adaptive simulation**: implement validated Python domain models, controller state machine, deterministic traffic simulation, JSON configuration, CLI, and tests.
3. **C++ reference**: implement the equivalent phase-selection rule, argument validation, and CTest coverage.
4. **Quality automation**: add dependency-light CI, CodeQL scanning, Dependabot, and release automation.
5. **Documentation and release**: document setup, operation, architecture, algorithm, limitations, deployment considerations, changelog, and progress; publish an annotated release.
6. **Final verification**: inspect the final branch, backup refs, release refs, automated checks, and repository state.

## Engineering decisions

- Python 3.10+ and the Python standard library are sufficient for the simulator; no third-party runtime dependency is required.
- C++17 and CMake 3.20+ are used for the independent phase-selection reference.
- The simulated intersection has four approaches (N, S, E, W) and two non-conflicting phases (NS and EW).
- Traffic arrivals use a seeded Poisson process. This makes runs reproducible for the same scenario and seed, while remaining an approximation of real traffic.
- Safety clearance intervals are explicit simulation states. No vehicle service occurs during yellow or all-red.
- The algorithm is intentionally transparent and deterministic apart from seeded arrivals. It is not presented as a trained AI model or production traffic-controller firmware.
- Hardware integration, live sensors, map routing, signal cabinet control, cloud services, and field deployment are out of scope because the repository has no existing integration contracts, credentials, or hardware specifications.

## Final verification notes

- GitHub Actions performs a clean checkout from the published repository and runs the Python matrix, C++ build/tests, and CodeQL analyses. A separate local clone could not be completed because outbound DNS resolution from the agent environment was unavailable.
- CI run 51087356438 passed all five jobs on main commit 946ff1b2563624c05691dace1ce5d6c80fe73be7.
- CodeQL run 51087356433 passed both Python and C++ analysis jobs on the same commit.
- Release run 51087444060 succeeded. It created the annotated backup-before-agent tag at af8c1444af050337935fadad11e03ae0bd8274c2 and verified the existing v1.0.0 tag/release.
- v1.0.0 is an annotated tag at 23d2c7e058ebe6463c9b890946ce63342ec755f1, the release candidate commit that passed CI and CodeQL. The release was not overwritten by the later backup-tag workflow change.
- No hosted deployment target or production application configuration exists. ATLAS is a local CLI simulator; no live URL or field deployment is applicable.
