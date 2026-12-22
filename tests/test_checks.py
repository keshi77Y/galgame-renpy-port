"""Inject faults into synthetic records. No SDK or live device required."""
import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "galgame-renpy-port" / "scripts"))
import check_port as cp


class PortTest(unittest.TestCase):
    def setUp(self):
        self.c = cp.read(cp.ASSETS / "contract.json")
        self.o = cp.read(cp.ASSETS / "observed.json")

    def layout(self):
        return " | ".join(cp.check_layout(self.c, self.o))

    def steps(self):
        return " | ".join(cp.check_steps(self.c, self.o))

    def test_published_mistap(self):
        fixture = Path(__file__).resolve().parents[1] / "examples" / "mistap.json"
        self.o = cp.read(fixture)
        issues = cp.check_steps(self.c, self.o)
        self.assertEqual(len(issues), 1)
        self.assertTrue(issues[0].startswith("step 7:"))
        self.assertEqual(self.layout(), "")

    def test_clean_fixture(self):
        self.assertEqual((self.layout(), self.steps()), ("", ""))

    def test_empty_quick_slot_consumes_tap(self):
        self.o["steps"][6][2] += 1
        self.assertIn("step 7:", self.steps())

    def test_settings_back_one_level(self):
        self.o["steps"][4][3] = "play"
        self.assertIn("step 5:", self.steps())

    def test_wake_cannot_advance(self):
        self.o["steps"][11][1] = "advance"
        self.assertIn("step 12:", self.steps())

    def test_load_restores_history(self):
        self.o["steps"][9][4] += 1
        self.assertIn("step 10:", self.steps())

    def test_duplicate_input(self):
        self.o["steps"].append(self.o["steps"][-1])
        self.assertIn("step count", self.steps())

    def test_pending_actions(self):
        self.o["steps"].pop()
        self.assertIn("step count", self.steps())

    def test_incomplete_steps(self):
        for bad in ([], [["tap"]], [["tap", "advance", True, "play", 1]]):
            with self.assertRaises(ValueError):
                cp.validate_steps({"steps": bad})

    def test_inset_violation(self):
        self.o["controls"]["back"][0] = 19
        self.assertIn("unsafe back", self.layout())

    def test_actual_overlap(self):
        self.o["controls"]["menu"][0] -= 100
        self.assertIn("overlap", self.layout())

    def test_touch_too_small(self):
        self.o["controls"]["hide"][2] = 119
        self.assertIn("small hide", self.layout())

    def test_missing_and_extra(self):
        self.o["controls"]["new"] = self.o["controls"].pop("menu")
        self.assertIn("missing menu", self.layout())
        self.assertIn("unexpected new", self.layout())

    def test_error_boundary(self):
        self.o["controls"]["hide"][0] += 4
        self.assertEqual(self.layout(), "")
        self.o["controls"]["hide"][0] += 1
        self.assertIn("offset hide", self.layout())

    def test_letterbox(self):
        self.o["frame"][1] += 104
        for rect in self.o["controls"].values():
            rect[1] += 52
        self.assertEqual(self.layout(), "")

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            cp.unique([("a", 1), ("a", 2)])

    def test_invalid_geometry(self):
        for key, value in (("density", 0), ("insets", [2000, 0, 2000, 0]),
                           ("controls", {}), ("frame", [float("nan"), 1])):
            with self.assertRaises(ValueError):
                cp.check_layout(self.c, {**self.o, key: value})

    def test_invalid_file_code(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cp.main(["--observed", str(cp.ASSETS / "absent.json")]), 2)


if __name__ == "__main__":
    unittest.main()
