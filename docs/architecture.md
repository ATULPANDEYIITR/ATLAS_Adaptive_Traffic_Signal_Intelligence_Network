# Architecture

## Runtime components

The Python application uses a source-layout package under src/atlas and a small root-level main.py launcher so it can run directly from a checkout without an installation step.

- models.py owns immutable SignalConfig and TrafficScenario values. It validates types, bounds, finite numeric values, and the exact set of four approaches. JSON decoding rejects unknown fields rather than silently ignoring configuration mistakes.
- controller.py owns the two-phase signal state machine. It evaluates queue demand while green and changes through yellow and all-red before activating the opposing phase.
- simulation.py generates seeded arrivals, maintains FIFO arrival timestamps per approach, serves vehicles only when their compatible phase is green, and computes delay and queue metrics. A conservation check fails the run if an arrived vehicle is neither served nor still queued.
- cli.py validates command-line input, loads JSON scenarios, applies explicit duration/seed overrides, and writes machine-readable JSON.

## C++ reference

include/atlas/controller.hpp contains the same queue-pressure and timing decision in a small header-only C++17 API. main.cpp validates user input and exposes the decision as JSON. It is intentionally a phase-selection reference, not a second traffic simulator.

## Data flow

1. The CLI constructs a validated scenario from defaults or JSON.
2. The simulation uses the scenario seed to generate per-approach arrival counts each second.
3. The controller receives current queue lengths and advances one signal-state interval.
4. The simulator serves FIFO vehicles only on the approaches allowed by the active green phase.
5. Metrics are serialized to JSON after verifying vehicle conservation.

## Extension points

The simulator can later accept recorded arrival traces, richer movement phases, pedestrian calls, transit priority, or calibrated saturation rates. Each extension must preserve the signal-conflict model, explicit clearance timing, deterministic replay, and independent test coverage. Hardware control is not an extension point until a separate safety architecture and approved interface are supplied.
