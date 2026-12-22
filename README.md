# ATLAS: Adaptive Traffic Signal Intelligence Network

ATLAS is a local-first, reproducible simulation and reference implementation for adaptive signal timing at a four-approach road intersection. It compares north/south and east/west queue demand, applies minimum and maximum green limits, and inserts yellow and all-red clearance periods before a conflicting phase receives green.

> **Safety boundary:** ATLAS is an educational and engineering demonstrator. It is not certified traffic-control software and must not be connected to public-road signal hardware. Real deployments require a traffic-engineering safety case, jurisdictional approval, validated conflict matrices, fail-safe hardware, independent testing, and field acceptance.

## What is included

- A Python 3.10+ simulator using only the Python standard library.
- Seeded Poisson vehicle arrivals for four approaches, making repeated scenarios reproducible.
- Demand-responsive NS/EW phase selection with configurable minimum green, maximum green, yellow, all-red, queue-pressure threshold, lane count, and saturation capacity.
- Per-approach arrival, throughput, residual-queue, average-wait, maximum-wait, and peak-queue metrics.
- An auditable signal event timeline recording state transitions and the reason for each completed phase change.
- Vehicle-conservation and signal-duration invariants checked during every run.
- JSON scenario input and JSON result output through a command-line interface.
- An independent C++17 phase-selection reference and CTest coverage.
- Python unit and integration tests plus GitHub Actions checks.

## Requirements

| Component | Requirement |
|---|---|
| Python simulator | Python 3.10 or newer; no third-party runtime packages |
| C++ reference | C++17 compiler and CMake 3.20 or newer |
| Automated tests | Python standard library unittest; CTest for C++ |

## Quick start: Python

From the repository root:

~~~bash
python main.py simulate
~~~

Run the supplied scenario:

~~~bash
python main.py simulate --config config/example_scenario.json
~~~

Override the duration and random seed:

~~~bash
python main.py simulate --config config/example_scenario.json --duration 1800 --seed 21
~~~

Write the JSON result to a file:

~~~bash
python main.py simulate --config config/example_scenario.json --output results/run.json
~~~

The result reports total arrivals, departures and residual queues; average and maximum wait for served vehicles; maximum total and per-approach queues; phase timing; per-approach statistics; completed switches by decision reason; and the signal event timeline. The simulator checks vehicle conservation both overall and separately for each approach:

`arrivals = served + waiting`

Average waiting time describes served vehicles only. Vehicles still queued at the end are counted as waiting and are not assigned a fictitious departure time.

## Scenario configuration

`config/example_scenario.json` is the complete example. Its top-level fields are:

- `duration_seconds`: simulation duration from 1 to 86,400 seconds.
- `seed`: non-negative 32-bit seed for the arrival generator.
- `arrivals_per_hour`: required non-negative vehicle arrival rates for exactly north, south, east, and west, each capped at 36,000 vehicles/hour.
- `signal`: signal timing and service settings.

Signal settings include `min_green_seconds`, `max_green_seconds`, `yellow_seconds`, `all_red_seconds`, `switch_threshold`, `capacity_vph_per_lane`, and `lanes_per_approach`. Invalid, unknown, non-finite, or out-of-range values are rejected with a non-zero CLI exit. See the algorithm notes for the assumptions behind these values.

## Build and test the C++ reference

~~~bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
~~~

The C++ executable accepts the current phase, queue lengths for the four approaches, elapsed green time, and optional minimum/maximum green values:

~~~bash
./build/atlas_signal_cli NS 10 10 30 30 20 10 60
~~~

On Windows, use the `atlas_signal_cli.exe` executable generated in the selected CMake build directory. The program prints a JSON decision and returns exit code 2 for invalid input.

## Run the Python tests

~~~bash
python -m unittest discover -s tests -v
~~~

No package installation is needed. Tests cover scenario validation, JSON round-tripping, minimum/maximum green behavior, exact clearance transitions, deterministic runs, per-approach and total vehicle conservation, peak queue accounting, incomplete end-of-run switches, and CLI success/failure paths.

## Architecture

~~~text
main.py
  └── src/atlas/cli.py
        ├── models.py       validated scenario and signal settings
        ├── controller.py   phase decision and clearance state machine
        └── simulation.py   arrivals, queues, service, metrics, event trace

main.cpp
  └── include/atlas/controller.hpp  C++17 phase-selection reference

config/example_scenario.json
  └── reproducible example demand profile

tests/                         Python unit/integration tests
tests/cpp/                     C++ controller tests
.github/workflows/             CI, CodeQL, and release automation
~~~

More detail is available in `docs/architecture.md`, `docs/algorithm.md`, and `docs/deployment.md`.

## Configuration and environment

The application does not require credentials, network access, a database, or environment variables. `.env.example` records this intentionally. All runtime settings belong in the scenario JSON file or documented command-line overrides. Do not place secrets in scenario files.

## CI and security checks

GitHub Actions tests Python 3.10 through 3.13, lints and compiles Python, runs the CLI smoke test, builds the C++17 targets, and runs CTest. CodeQL scans the Python and C++ code. Dependabot checks GitHub Actions dependencies monthly.

## Releases

`RELEASE_VERSION` is the source of the release version. After a commit changing this file reaches `main` and both CI and CodeQL pass for that exact commit, release automation verifies CI and CodeQL for that exact commit, creates the annotated `backup-before-agent` tag at the original starter commit if absent, then creates an annotated `v<version>` Git tag and a GitHub release with generated notes. Use a new semantic version for each release; existing tags and releases are not overwritten.

## Deployment

Run ATLAS as a local simulation or in a controlled CI environment. There is no hosted service, hardware adapter, sensor ingestion path, or public endpoint in this repository. Deployment guidance and the explicit operational boundary are in `docs/deployment.md`.

## Troubleshooting

- Python is not found: install Python 3.10+ and ensure it is available on PATH; on some systems use `python3`.
- Invalid scenario error: check that all four approach rates are present, numbers are finite and non-negative, and no unknown JSON keys are present.
- CMake cannot find a compiler: install a C++17-capable compiler and configure CMake again.
- CTest reports a failure: rebuild after changing source files, then rerun `ctest --test-dir build --output-on-failure`.
- A queue remains at the end: the simulation ended with vehicles still waiting; increase the duration or adjust the scenario and signal capacity. Remaining vehicles are reported, not silently discarded.
- A release workflow skips a version: check that `RELEASE_VERSION` contains a valid `major.minor.patch` value and that successful CI and CodeQL runs exist for the `main` commit that changed it. Existing version tags are intentionally not replaced.

## Project status

See `PLAN.md` for the definition of done and prioritized milestones, `PROGRESS.md` for verified progress and blockers, and `CHANGELOG.md` for recorded changes.
