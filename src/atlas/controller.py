"""Demand-responsive, safety-clearance-aware intersection controller."""

from dataclasses import dataclass
from enum import Enum
from typing import Mapping

from .models import SignalConfig


class Phase(str, Enum):
    NS = "NS"
    EW = "EW"


class SignalState(str, Enum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    ALL_RED = "ALL_RED"


PHASE_APPROACHES = {
    Phase.NS: ("north", "south"),
    Phase.EW: ("east", "west"),
}


@dataclass(frozen=True)
class SignalSnapshot:
    phase: Phase
    state: SignalState
    phase_elapsed_seconds: int
    state_elapsed_seconds: int
    transition_reason: str | None = None


class AdaptiveSignalController:
    """Two-phase controller with explicit yellow and all-red intervals."""

    def __init__(self, config: SignalConfig | None = None) -> None:
        self.config = config or SignalConfig()
        self.phase = Phase.NS
        self.state = SignalState.GREEN
        self.phase_elapsed = 0
        self.state_elapsed = 0
        self.phase_switches = 0

    def step(self, queues: Mapping[str, int]) -> SignalSnapshot:
        if set(queues) != {"north", "south", "east", "west"}:
            raise ValueError("queues must contain exactly north, south, east, and west")
        for approach, count in queues.items():
            if isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise ValueError(f"queue length for {approach} must be a non-negative integer")

        transition_reason: str | None = None
        if self.state is SignalState.GREEN:
            current_demand = sum(queues[name] for name in PHASE_APPROACHES[self.phase])
            other_phase = Phase.EW if self.phase is Phase.NS else Phase.NS
            opposing_demand = sum(queues[name] for name in PHASE_APPROACHES[other_phase])
            reached_maximum = self.phase_elapsed >= self.config.max_green_seconds
            pressure_requires_switch = (
                self.phase_elapsed >= self.config.min_green_seconds
                and opposing_demand > current_demand * self.config.switch_threshold
            )
            if reached_maximum or pressure_requires_switch:
                self.state = SignalState.YELLOW
                self.state_elapsed = 0
                transition_reason = (
                    "maximum_green_reached" if reached_maximum else "opposing_demand_higher"
                )
        elif self.state is SignalState.YELLOW and self.state_elapsed >= self.config.yellow_seconds:
            self.state = SignalState.ALL_RED
            self.state_elapsed = 0
            transition_reason = "yellow_complete"
        elif self.state is SignalState.ALL_RED and self.state_elapsed >= self.config.all_red_seconds:
            self.phase = Phase.EW if self.phase is Phase.NS else Phase.NS
            self.state = SignalState.GREEN
            self.phase_elapsed = 0
            self.state_elapsed = 0
            self.phase_switches += 1
            transition_reason = "all_red_complete"

        if self.state is SignalState.GREEN:
            self.phase_elapsed += 1
        else:
            self.state_elapsed += 1
        return SignalSnapshot(
            self.phase,
            self.state,
            self.phase_elapsed,
            self.state_elapsed,
            transition_reason,
        )
