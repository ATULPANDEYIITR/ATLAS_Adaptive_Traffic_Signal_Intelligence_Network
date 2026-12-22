"""Validated scenario and signal configuration models for ATLAS."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from types import MappingProxyType
from typing import Any, Mapping

APPROACHES = ("north", "south", "east", "west")
DEFAULT_ARRIVALS_PER_HOUR = {
    "north": 420.0,
    "south": 380.0,
    "east": 650.0,
    "west": 610.0,
}


def _require_integer(name: str, value: Any, minimum: int, maximum: int | None = None) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value < minimum or (maximum is not None and value > maximum):
        upper = f" and at most {maximum}" if maximum is not None else ""
        raise ValueError(f"{name} must be at least {minimum}{upper}")


def _require_finite_number(name: str, value: Any, minimum: float, maximum: float | None = None) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    if not math.isfinite(float(value)):
        raise ValueError(f"{name} must be finite")
    if value < minimum or (maximum is not None and value > maximum):
        upper = f" and at most {maximum:g}" if maximum is not None else ""
        raise ValueError(f"{name} must be at least {minimum:g}{upper}")


@dataclass(frozen=True)
class SignalConfig:
    """Timing and capacity settings for one simulated intersection."""

    min_green_seconds: int = 10
    max_green_seconds: int = 60
    yellow_seconds: int = 3
    all_red_seconds: int = 1
    switch_threshold: float = 1.2
    capacity_vph_per_lane: float = 1800.0
    lanes_per_approach: int = 1

    def __post_init__(self) -> None:
        _require_integer("min_green_seconds", self.min_green_seconds, 1, 600)
        _require_integer("max_green_seconds", self.max_green_seconds, 1, 900)
        if self.max_green_seconds < self.min_green_seconds:
            raise ValueError("max_green_seconds must be greater than or equal to min_green_seconds")
        _require_integer("yellow_seconds", self.yellow_seconds, 1, 30)
        _require_integer("all_red_seconds", self.all_red_seconds, 1, 10)
        _require_finite_number("switch_threshold", self.switch_threshold, 1.0, 10.0)
        if self.switch_threshold <= 1.0:
            raise ValueError("switch_threshold must be greater than 1.0")
        _require_finite_number("capacity_vph_per_lane", self.capacity_vph_per_lane, 1.0, 3600.0)
        _require_integer("lanes_per_approach", self.lanes_per_approach, 1, 8)


@dataclass(frozen=True)
class TrafficScenario:
    """A reproducible demand profile and signal configuration."""

    duration_seconds: int = 900
    seed: int = 7
    arrivals_per_hour: Mapping[str, float] = field(default_factory=lambda: dict(DEFAULT_ARRIVALS_PER_HOUR))
    signal: SignalConfig = field(default_factory=SignalConfig)

    def __post_init__(self) -> None:
        _require_integer("duration_seconds", self.duration_seconds, 1, 86400)
        _require_integer("seed", self.seed, 0, 2**32 - 1)
        if not isinstance(self.arrivals_per_hour, Mapping):
            raise ValueError("arrivals_per_hour must be an object keyed by north, south, east, and west")
        supplied = set(self.arrivals_per_hour)
        expected = set(APPROACHES)
        if supplied != expected:
            missing = sorted(expected - supplied)
            extra = sorted(supplied - expected)
            details = []
            if missing:
                details.append(f"missing: {', '.join(missing)}")
            if extra:
                details.append(f"unknown: {', '.join(extra)}")
            raise ValueError("arrivals_per_hour must contain exactly north, south, east, and west (" + "; ".join(details) + ")")
        validated: dict[str, float] = {}
        for approach in APPROACHES:
            _require_finite_number(f"arrivals_per_hour.{approach}", self.arrivals_per_hour[approach], 0.0, 36000.0)
            validated[approach] = float(self.arrivals_per_hour[approach])
        if not isinstance(self.signal, SignalConfig):
            raise ValueError("signal must be a SignalConfig instance")
        object.__setattr__(self, "arrivals_per_hour", MappingProxyType(validated))


def scenario_from_dict(data: Any) -> TrafficScenario:
    """Build a scenario from decoded JSON, rejecting unknown keys."""
    if not isinstance(data, dict):
        raise ValueError("scenario JSON must contain an object")
    allowed = {"duration_seconds", "seed", "arrivals_per_hour", "signal"}
    unknown = set(data) - allowed
    if unknown:
        raise ValueError("unknown scenario field(s): " + ", ".join(sorted(unknown)))
    signal_data = data.get("signal", {})
    if not isinstance(signal_data, dict):
        raise ValueError("signal must be an object")
    signal_fields = set(SignalConfig.__dataclass_fields__)
    unknown_signal = set(signal_data) - signal_fields
    if unknown_signal:
        raise ValueError("unknown signal field(s): " + ", ".join(sorted(unknown_signal)))
    return TrafficScenario(
        duration_seconds=data.get("duration_seconds", 900),
        seed=data.get("seed", 7),
        arrivals_per_hour=data.get("arrivals_per_hour", DEFAULT_ARRIVALS_PER_HOUR),
        signal=SignalConfig(**signal_data),
    )


def scenario_to_dict(scenario: TrafficScenario) -> dict[str, Any]:
    """Return a JSON-serializable representation of a validated scenario."""
    return {
        "duration_seconds": scenario.duration_seconds,
        "seed": scenario.seed,
        "arrivals_per_hour": dict(scenario.arrivals_per_hour),
        "signal": {
            "min_green_seconds": scenario.signal.min_green_seconds,
            "max_green_seconds": scenario.signal.max_green_seconds,
            "yellow_seconds": scenario.signal.yellow_seconds,
            "all_red_seconds": scenario.signal.all_red_seconds,
            "switch_threshold": scenario.signal.switch_threshold,
            "capacity_vph_per_lane": scenario.signal.capacity_vph_per_lane,
            "lanes_per_approach": scenario.signal.lanes_per_approach,
        },
    }
