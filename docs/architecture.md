# Architecture

## Runtime components

The Python application uses a source-layout package under `src/atlas` and a small root-level `main.py` launcher so it can run directly from a checkout without an installation step.

- `models.py` owns immutable `SignalConfig` and `TrafficScenario` values. It validates types, bounds, finite numeric values, and the exact set of four approaches. JSON decoding rejects unknown fields rather than silently ignoring configuration mistakes.
- `controller.py` owns the two-phase signal state machine. It evaluates queue demand while green and changes through yellow and all-red before activating the opposing phase. Each state transition includes a reason code.
- `simulation.py` generates seeded arrivals, maintains FIFO arrival timestamps per approach, serves vehicles only when their compatible phase is green, and computes aggregate and per-approach metrics. It records a transition event timeline and checks vehicle conservation, state-duration accounting, and completed-switch accounting.
- `cli.py` validates command-line input, loads JSON scenarios, applies explicit duration/seed overrides, and writes machine-readable JSON.

## C++ reference

`include/atlas/controller.hpp` contains the same queue-pressure and timing decision in a small header-only C++17 API. `main.cpp` validates user input and exposes the decision as JSON. It is intentionally a phase-selection reference, not a second traffic simulator. Both the phase decision and phase-name conversion reject invalid enum values.

## Data flow

1. The CLI constructs a validated scenario from defaults or JSON.
2. The simulation uses the scenario seed to generate per-approach arrival counts each second.
3. Queue lengths are measured after arrivals and before service. The peak queue metrics therefore include transient demand that might be served during the same time step.
4. The controller receives current queue lengths and advances one signal-state interval.
5. The simulator records transitions, serves FIFO vehicles only on the approaches allowed by the active green phase, and tracks departure delay by approach.
6. The result includes totals, per-approach statistics, completed switch reasons, and the signal event timeline.
7. Before returning, the simulator verifies overall and per-approach vehicle conservation, full signal-state time accounting, and completed phase-switch accounting.

## Event timeline

Every result contains a `signal_events` list. The first event records the initial north/south green at elapsed time zero. Further events are emitted only when the state changes. `time_seconds` is elapsed simulation time at the start of the new state. `reason` identifies the switch decision or completed clearance transition. A switch request that has not completed its yellow and all-red intervals by the end of the run is visible in the event trace but is not counted as a completed phase switch.

## Extension points

The simulator can later accept recorded arrival traces, richer movement phases, pedestrian calls, transit priority, or calibrated saturation rates. Each extension must preserve the signal-conflict model, explicit clearance timing, deterministic replay, event trace integrity, and independent test coverage. Hardware control is not an extension point until a separate safety architecture and approved interface are supplied.
