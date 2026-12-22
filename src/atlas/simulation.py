"""Seeded, discrete-time traffic simulation for a single four-way junction."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import math
import random
from typing import Any

from .controller import AdaptiveSignalController, PHASE_APPROACHES, Phase, SignalState
from .models import APPROACHES, TrafficScenario


def _poisson_sample(rate_per_second: float, generator: random.Random) -> int:
    """Sample a Poisson count using Knuth's algorithm (scenario rate <= 10/s)."""
    if rate_per_second <= 0.0:
        return 0
    limit = math.exp(-rate_per_second)
    product = 1.0
    count = 0
    while product > limit:
        count += 1
        product *= generator.random()
    return count - 1


@dataclass(frozen=True)
class SimulationResult:
    duration_seconds: int
    seed: int
    total_arrived: int
    total_served: int
    waiting_vehicles: int
    average_wait_seconds: float
    max_wait_seconds: int
    max_total_queue: int
    phase_switches: int
    green_seconds_by_phase: dict[str, int]
    yellow_seconds: int
    all_red_seconds: int
    final_queues: dict[str, int]
    arrivals_by_approach: dict[str, int]
    served_by_approach: dict[str, int]
    waiting_by_approach: dict[str, int]
    average_wait_by_approach_seconds: dict[str, float]
    max_wait_by_approach_seconds: dict[str, int]
    max_queue_by_approach: dict[str, int]
    phase_switches_by_reason: dict[str, int]
    signal_events: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return {
            "duration_seconds": self.duration_seconds,
            "seed": self.seed,
            "total_arrived": self.total_arrived,
            "total_served": self.total_served,
            "waiting_vehicles": self.waiting_vehicles,
            "average_wait_seconds": round(self.average_wait_seconds, 3),
            "max_wait_seconds": self.max_wait_seconds,
            "max_total_queue": self.max_total_queue,
            "phase_switches": self.phase_switches,
            "green_seconds_by_phase": dict(self.green_seconds_by_phase),
            "yellow_seconds": self.yellow_seconds,
            "all_red_seconds": self.all_red_seconds,
            "final_queues": dict(self.final_queues),
            "arrivals_by_approach": dict(self.arrivals_by_approach),
            "served_by_approach": dict(self.served_by_approach),
            "waiting_by_approach": dict(self.waiting_by_approach),
            "average_wait_by_approach_seconds": {
                name: round(value, 3)
                for name, value in self.average_wait_by_approach_seconds.items()
            },
            "max_wait_by_approach_seconds": dict(self.max_wait_by_approach_seconds),
            "max_queue_by_approach": dict(self.max_queue_by_approach),
            "phase_switches_by_reason": dict(self.phase_switches_by_reason),
            "signal_events": [dict(event) for event in self.signal_events],
        }


class TrafficSimulation:
    """Run a reproducible simulation; no external services or packages required."""

    def run(self, scenario: TrafficScenario) -> SimulationResult:
        if not isinstance(scenario, TrafficScenario):
            raise ValueError("scenario must be a TrafficScenario")
        generator = random.Random(scenario.seed)
        queues: dict[str, deque[int]] = {name: deque() for name in APPROACHES}
        service_credit = {name: 0.0 for name in APPROACHES}
        controller = AdaptiveSignalController(scenario.signal)
        arrivals_by_approach = {name: 0 for name in APPROACHES}
        served_by_approach = {name: 0 for name in APPROACHES}
        wait_seconds_by_approach = {name: 0 for name in APPROACHES}
        max_wait_by_approach = {name: 0 for name in APPROACHES}
        max_queue_by_approach = {name: 0 for name in APPROACHES}
        phase_switches_by_reason = {
            "opposing_demand_higher": 0,
            "maximum_green_reached": 0,
        }
        pending_switch_reason: str | None = None
        signal_events: list[dict[str, Any]] = [
            {
                "time_seconds": 0,
                "phase": Phase.NS.value,
                "state": SignalState.GREEN.value,
                "reason": "simulation_start",
            }
        ]
        total_arrived = 0
        total_served = 0
        total_wait_seconds = 0
        max_wait_seconds = 0
        max_total_queue = 0
        green_seconds = {Phase.NS.value: 0, Phase.EW.value: 0}
        yellow_seconds = 0
        all_red_seconds = 0

        arrivals_per_second = {
            name: scenario.arrivals_per_hour[name] / 3600.0 for name in APPROACHES
        }
        service_per_second = (
            scenario.signal.capacity_vph_per_lane
            * scenario.signal.lanes_per_approach
            / 3600.0
        )

        for second in range(scenario.duration_seconds):
            for approach in APPROACHES:
                arrivals = _poisson_sample(arrivals_per_second[approach], generator)
                if arrivals:
                    queues[approach].extend([second] * arrivals)
                    arrivals_by_approach[approach] += arrivals
                    total_arrived += arrivals

            # Measure queues after arrivals and before departures so peak demand is not hidden.
            queue_lengths = {name: len(queue) for name, queue in queues.items()}
            for approach, length in queue_lengths.items():
                max_queue_by_approach[approach] = max(max_queue_by_approach[approach], length)
            max_total_queue = max(max_total_queue, sum(queue_lengths.values()))

            snapshot = controller.step(queue_lengths)
            if snapshot.transition_reason is not None:
                signal_events.append(
                    {
                        "time_seconds": second,
                        "phase": snapshot.phase.value,
                        "state": snapshot.state.value,
                        "reason": snapshot.transition_reason,
                    }
                )
                if snapshot.state is SignalState.YELLOW:
                    pending_switch_reason = snapshot.transition_reason
                elif snapshot.state is SignalState.GREEN and snapshot.transition_reason == "all_red_complete":
                    if pending_switch_reason not in phase_switches_by_reason:
                        raise RuntimeError("completed phase switch has no recorded decision reason")
                    phase_switches_by_reason[pending_switch_reason] += 1
                    pending_switch_reason = None

            if snapshot.state is SignalState.GREEN:
                green_seconds[snapshot.phase.value] += 1
                allowed = PHASE_APPROACHES[snapshot.phase]
                for approach in allowed:
                    service_credit[approach] += service_per_second
                    queue = queues[approach]
                    while service_credit[approach] >= 1.0 and queue:
                        arrival_second = queue.popleft()
                        wait = second - arrival_second
                        total_wait_seconds += wait
                        wait_seconds_by_approach[approach] += wait
                        max_wait_seconds = max(max_wait_seconds, wait)
                        max_wait_by_approach[approach] = max(
                            max_wait_by_approach[approach], wait
                        )
                        total_served += 1
                        served_by_approach[approach] += 1
                        service_credit[approach] -= 1.0
                    if not queue:
                        service_credit[approach] = 0.0
                for approach in set(APPROACHES) - set(allowed):
                    service_credit[approach] = 0.0
            elif snapshot.state is SignalState.YELLOW:
                yellow_seconds += 1
                service_credit = {name: 0.0 for name in APPROACHES}
            else:
                all_red_seconds += 1
                service_credit = {name: 0.0 for name in APPROACHES}

        final_queues = {name: len(queue) for name, queue in queues.items()}
        waiting_vehicles = sum(final_queues.values())
        waiting_by_approach = dict(final_queues)
        average_wait = total_wait_seconds / total_served if total_served else 0.0
        average_wait_by_approach = {
            name: wait_seconds_by_approach[name] / served_by_approach[name]
            if served_by_approach[name]
            else 0.0
            for name in APPROACHES
        }

        for approach in APPROACHES:
            if arrivals_by_approach[approach] != (
                served_by_approach[approach] + waiting_by_approach[approach]
            ):
                raise RuntimeError(f"vehicle conservation invariant failed for {approach}")
        if total_arrived != total_served + waiting_vehicles:
            raise RuntimeError("vehicle conservation invariant failed")
        if sum(green_seconds.values()) + yellow_seconds + all_red_seconds != scenario.duration_seconds:
            raise RuntimeError("signal-state duration invariant failed")
        if sum(phase_switches_by_reason.values()) != controller.phase_switches:
            raise RuntimeError("completed phase-switch accounting invariant failed")

        return SimulationResult(
            duration_seconds=scenario.duration_seconds,
            seed=scenario.seed,
            total_arrived=total_arrived,
            total_served=total_served,
            waiting_vehicles=waiting_vehicles,
            average_wait_seconds=average_wait,
            max_wait_seconds=max_wait_seconds,
            max_total_queue=max_total_queue,
            phase_switches=controller.phase_switches,
            green_seconds_by_phase=green_seconds,
            yellow_seconds=yellow_seconds,
            all_red_seconds=all_red_seconds,
            final_queues=final_queues,
            arrivals_by_approach=arrivals_by_approach,
            served_by_approach=served_by_approach,
            waiting_by_approach=waiting_by_approach,
            average_wait_by_approach_seconds=average_wait_by_approach,
            max_wait_by_approach_seconds=max_wait_by_approach,
            max_queue_by_approach=max_queue_by_approach,
            phase_switches_by_reason=phase_switches_by_reason,
            signal_events=signal_events,
        )
