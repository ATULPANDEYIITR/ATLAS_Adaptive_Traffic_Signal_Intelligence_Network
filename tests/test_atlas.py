"""Unit and integration tests for the ATLAS Python simulator."""
from __future__ import annotations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from atlas.controller import AdaptiveSignalController, Phase, SignalState  # noqa: E402
from atlas.models import SignalConfig, TrafficScenario, scenario_from_dict, scenario_to_dict  # noqa: E402
from atlas.simulation import TrafficSimulation  # noqa: E402

class ScenarioValidationTests(unittest.TestCase):
    def test_default_scenario_is_valid(self):
        scenario = TrafficScenario()
        self.assertEqual(scenario.duration_seconds, 900)
        self.assertEqual(set(scenario.arrivals_per_hour), {"north", "south", "east", "west"})
    def test_negative_duration_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duration_seconds"):
            TrafficScenario(duration_seconds=0)
    def test_missing_approach_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "exactly north"):
            TrafficScenario(arrivals_per_hour={"north": 1, "south": 1, "east": 1})
    def test_non_finite_demand_is_rejected(self):
        rates = {"north": 1, "south": 1, "east": 1, "west": float("nan")}
        with self.assertRaisesRegex(ValueError, "finite"):
            TrafficScenario(arrivals_per_hour=rates)
    def test_inconsistent_signal_timings_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "greater than or equal"):
            SignalConfig(min_green_seconds=30, max_green_seconds=20)
    def test_unknown_json_field_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown scenario field"):
            scenario_from_dict({"duration_seconds": 20, "unexpected": True})
    def test_scenario_json_round_trip(self):
        original = TrafficScenario(duration_seconds=120, seed=42)
        decoded = scenario_from_dict(scenario_to_dict(original))
        self.assertEqual(scenario_to_dict(decoded), scenario_to_dict(original))

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.config = SignalConfig(min_green_seconds=2, max_green_seconds=5, yellow_seconds=2, all_red_seconds=1)
        self.controller = AdaptiveSignalController(self.config)
        self.high_east_west = {"north": 0, "south": 0, "east": 20, "west": 20}
    def test_minimum_green_is_enforced(self):
        first = self.controller.step(self.high_east_west)
        second = self.controller.step(self.high_east_west)
        self.assertEqual(first.state, SignalState.GREEN)
        self.assertEqual(second.state, SignalState.GREEN)
        self.assertEqual(self.controller.step(self.high_east_west).state, SignalState.YELLOW)
    def test_switch_uses_yellow_then_all_red_then_opposing_green(self):
        self.controller.step(self.high_east_west)
        self.controller.step(self.high_east_west)
        self.assertEqual(self.controller.step(self.high_east_west).state, SignalState.YELLOW)
        self.assertEqual(self.controller.step(self.high_east_west).state, SignalState.YELLOW)
        all_red = self.controller.step(self.high_east_west)
        self.assertEqual(all_red.state, SignalState.ALL_RED)
        next_green = self.controller.step(self.high_east_west)
        self.assertEqual(next_green.state, SignalState.GREEN)
        self.assertEqual(next_green.phase, Phase.EW)
        self.assertEqual(self.controller.phase_switches, 1)
    def test_maximum_green_forces_a_change_when_demand_is_equal(self):
        equal_demand = {"north": 5, "south": 5, "east": 5, "west": 5}
        states = [self.controller.step(equal_demand).state for _ in range(6)]
        self.assertIn(SignalState.YELLOW, states)
    def test_invalid_queue_is_rejected(self):
        invalid = dict(self.high_east_west, north=-1)
        with self.assertRaisesRegex(ValueError, "non-negative"):
            self.controller.step(invalid)

class SimulationTests(unittest.TestCase):
    def test_same_seed_produces_identical_results(self):
        scenario = TrafficScenario(duration_seconds=180, seed=91)
        simulator = TrafficSimulation()
        self.assertEqual(simulator.run(scenario), simulator.run(scenario))
    def test_vehicle_conservation_and_non_negative_metrics(self):
        result = TrafficSimulation().run(TrafficScenario(duration_seconds=600, seed=13))
        self.assertEqual(result.total_arrived, result.total_served + result.waiting_vehicles)
        self.assertGreaterEqual(result.total_arrived, result.total_served)
        self.assertGreaterEqual(result.average_wait_seconds, 0.0)
        self.assertEqual(result.waiting_vehicles, sum(result.final_queues.values()))
        self.assertGreater(result.phase_switches, 0)
        self.assertGreater(result.yellow_seconds, 0)
        self.assertGreater(result.all_red_seconds, 0)
    def test_zero_demand_has_no_arrivals_or_wait(self):
        scenario = TrafficScenario(duration_seconds=90, arrivals_per_hour={"north": 0, "south": 0, "east": 0, "west": 0})
        result = TrafficSimulation().run(scenario)
        self.assertEqual(result.total_arrived, 0)
        self.assertEqual(result.total_served, 0)
        self.assertEqual(result.average_wait_seconds, 0.0)

class CliTests(unittest.TestCase):
    def test_cli_emits_valid_json(self):
        completed = subprocess.run([sys.executable, str(ROOT / "main.py"), "simulate", "--duration", "60", "--seed", "3"], cwd=ROOT, check=True, capture_output=True, text=True)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["duration_seconds"], 60)
        self.assertEqual(payload["seed"], 3)
        self.assertIn("total_served", payload)
    def test_cli_writes_result_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "nested" / "result.json"
            subprocess.run([sys.executable, str(ROOT / "main.py"), "simulate", "--duration", "30", "--output", str(output_path)], cwd=ROOT, check=True, capture_output=True, text=True)
            payload = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["duration_seconds"], 30)
    def test_cli_rejects_invalid_config(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "invalid.json"
            config_path.write_text('{"duration_seconds": 0}', encoding="utf-8")
            completed = subprocess.run([sys.executable, str(ROOT / "main.py"), "simulate", "--config", str(config_path)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 2)
            self.assertIn("duration_seconds", completed.stderr)

if __name__ == "__main__":
    unittest.main()
