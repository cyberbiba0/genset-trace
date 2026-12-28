"""Render the actual YAML templates against synthetic sensor states."""
import math
from pathlib import Path
import unittest

try:
    import yaml
    from jinja2 import Environment, StrictUndefined
except ImportError as exc:
    raise unittest.SkipTest("Blueprint checks require Jinja2 and PyYAML") from exc

ROOT = Path(__file__).resolve().parents[1] / "home-assistant"


class InputLoader(yaml.SafeLoader):
    """Resolve blueprint input tags to the corresponding input names."""


InputLoader.add_constructor("!input", lambda loader, node: loader.construct_scalar(node))


def is_number(value):
    try:
        return math.isfinite(float(value))
    except (ValueError, TypeError):
        return False


class BlueprintTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = yaml.load((ROOT / "generator_power.yaml").read_text(), Loader=InputLoader)
        sample = yaml.safe_load((ROOT / "example.yaml").read_text())
        use = sample["template"][0]["use_blueprint"]
        cls.settings = use["input"]
        cls.variables = data["variables"]
        cls.declared = data["blueprint"]["input"]
        env = Environment(undefined=StrictUndefined)
        cls.available = env.from_string(data["sensor"]["availability"])
        cls.power = env.from_string(data["sensor"]["state"])

    def compute(self, values, units=("W", "W", "W", "W"), **overrides):
        settings = {**self.settings, **overrides}
        context = {k: settings[v] for k, v in self.variables.items()}
        ids = [settings[key + "_sensor"] for key in ("load", "solar", "battery", "grid")]
        context.update(states=lambda entity: str(values[ids.index(entity)]),
                       state_attr=lambda entity, attr: units[ids.index(entity)],
                       is_number=is_number)
        if self.available.render(**context).strip() == "True":
            return float(self.power.render(**context).strip())
        return None

    def test_example_inputs_match_blueprint(self):
        self.assertEqual(set(self.settings), set(self.declared))
        self.assertEqual(set(self.variables.values()), set(self.declared))
        for key, spec in self.declared.items():
            if "default" in spec:
                self.assertEqual(self.settings[key], spec["default"])

    def test_mixed_units_and_reversed_signs(self):
        self.assertEqual(self.compute([4, 1000, 3, 0], ("kW", "W", "kW", "W"),
                                      charging_positive=True), 6000)
        self.assertEqual(self.compute([4000, 1000, 0, 500], export_positive=True), 3500)
        self.assertEqual(self.compute([4000, 1000, 0, -500]), 3500)

    def test_threshold_and_calibration(self):
        self.assertEqual(self.compute([3000, 1000, 0, 0]), 0)
        self.assertEqual(self.compute([3000, 1000, 0, 0], cutoff_w=1000, correction=1.1), 2200)

    def test_unavailable_instead_of_misleading_power(self):
        for v in ("unknown", "unavailable", "nan", "inf", ""):
            self.assertIsNone(self.compute([3000, 0, 0, v]))
        self.assertIsNone(self.compute([3000, 0, 0, 0], ("W", "kWh", "W", "W")))
        self.assertIsNone(self.compute([3000, 0, 0, 0], grid_sensor=self.settings["load_sensor"]))
