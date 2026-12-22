"""Command-line interface for ATLAS."""

from __future__ import annotations

import argparse
from dataclasses import replace
import json
from pathlib import Path
import sys

from .models import TrafficScenario, scenario_from_dict
from .simulation import TrafficSimulation


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="atlas",
        description="Run a reproducible adaptive traffic-signal simulation.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    simulate = subparsers.add_parser("simulate", help="simulate a four-approach intersection")
    simulate.add_argument("--config", type=Path, help="JSON scenario file; defaults to the built-in scenario")
    simulate.add_argument("--duration", type=int, help="override simulation duration in seconds")
    simulate.add_argument("--seed", type=int, help="override the random seed")
    simulate.add_argument("--output", type=Path, help="write the JSON result to this file")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.config:
            scenario_data = json.loads(args.config.read_text(encoding="utf-8"))
            scenario = scenario_from_dict(scenario_data)
        else:
            scenario = TrafficScenario()
        if args.duration is not None:
            scenario = replace(scenario, duration_seconds=args.duration)
        if args.seed is not None:
            scenario = replace(scenario, seed=args.seed)
        result = TrafficSimulation().run(scenario)
        output = json.dumps(result.to_dict(), indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(output, encoding="utf-8")
            print(f"Wrote simulation result to {args.output}")
        else:
            sys.stdout.write(output)
        return 0
    except (OSError, json.JSONDecodeError, UnicodeError, ValueError, RuntimeError) as error:
        parser.exit(2, f"atlas: error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
