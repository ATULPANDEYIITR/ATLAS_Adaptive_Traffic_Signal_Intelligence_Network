# Adaptive signal algorithm and assumptions

## Intersection model

The reference intersection has four approaches: north, south, east, and west. It uses two compatible movement groups:

- **NS phase:** north and south approaches receive green together.
- **EW phase:** east and west approaches receive green together.

The model assumes the two groups do not conflict. It does not model individual turning movements, protected/permissive turns, pedestrian crossings, emergency pre-emption, rail crossings, or downstream blocking. Those omissions make this model unsuitable for direct signal-controller deployment.

## Phase selection

While a phase is green, its demand is the sum of the two active approach queue lengths. Opposing demand is calculated in the same way for the other phase. The controller:

1. Retains green until the configured minimum-green time has elapsed.
2. After minimum green, requests a phase change when opposing demand is greater than current demand multiplied by switch_threshold.
3. Forces a phase change when maximum green is reached, even when demand is balanced.
4. Executes the configured yellow interval, then the all-red interval, before enabling the opposing green phase.

The threshold must be greater than 1.0. A value of 1.2 means opposing demand must exceed current-phase demand by more than 20 percent before an early switch is requested. The maximum-green bound prevents an indefinitely extended phase in the simplified two-phase model.

## Simulation model

Each simulation step represents one second. For each approach, arrivals are sampled from a Poisson distribution using arrival_rate_vph / 3600 and a seeded Python random generator. Vehicles are stored in FIFO queues with their arrival second. Each green approach receives a fractional service credit based on capacity_vph_per_lane × lanes_per_approach / 3600; one vehicle is discharged for each full credit. Credits are cleared when an approach is not green or its queue becomes empty.

Waiting time is measured from a vehicle's arrival second to its simulated departure second. Average and maximum wait therefore describe served vehicles only. Vehicles still queued at the end contribute to waiting_vehicles and final_queues; they are not assigned a fictitious departure time.

## Reproducibility and invariants

The same validated scenario and seed produce the same run on supported Python versions. The simulation checks:

total_arrived = total_served + waiting_vehicles

Yellow and all-red intervals never serve vehicles. Only the active phase's two approaches are served during green. The tests check these rules through controller transition and simulation-level cases.

## Limitations

Poisson arrivals, constant saturation flow, one lane count per approach, two phases, and aggregate queues are simplifying assumptions. The simulator does not estimate real travel time, optimize a city network, train a machine-learning model, or account for signal coordination offsets. Calibrate the model against local measurements before using it for research conclusions, and do not use it to operate real traffic infrastructure.
