import json
import unittest
from pathlib import Path

from scripts.plan import render, validate

ROOT = Path(__file__).resolve().parents[1]


class PlanTest(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((ROOT / "examples/tea.json").read_text(encoding="utf-8"))

    def test_tea(self):
        self.assertEqual(len(self.plan["shots"]), 40)
        self.assertEqual(validate(self.plan), 500)
        doc = render(self.plan)
        self.assertIn("| 40 | [423, 500)", doc)
        self.assertIn("- [0, 58)", doc)
        self.assertEqual(doc.count("**画面**"), 40)
        self.assertEqual(doc.count("**动作**"), 40)

    def test_mini_example(self):
        text = (ROOT / "WORKFLOW.md").read_text(encoding="utf-8")
        mini = json.loads(text.split("```json")[1].split("```")[0])
        self.assertEqual(validate(mini), 100)
        self.assertIn("| 02 | [40, 100)", render(mini))

    def test_bad_shot(self):
        for key, value in (("edge", " "), ("link", None), ("frames", True),
                           ("frames", 0), ("frames", 5.1), ("caption", 4)):
            with self.subTest(key=key, value=value):
                shot = dict(self.plan["shots"][0], **{key: value})
                with self.assertRaisesRegex(ValueError, key):
                    validate(dict(self.plan, shots=[shot]))

    def test_timing(self):
        for override in ({"seconds": 19}, {"seconds": 20.01}, {"fps": 0},
                         {"fps": True}, {"shots": []}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                validate(dict(self.plan, **override))

    def test_fps_and_subtitles(self):
        shots = [dict(self.plan["shots"][0], frames=12) for _ in range(3)]
        del shots[1]["caption"]
        doc = render(dict(self.plan, shots=shots, fps=24, seconds=1.5))
        self.assertIn("- [0, 12)", doc)
        self.assertIn("- [24, 36)", doc)
        self.assertIn("1.000–1.500", doc)


if __name__ == "__main__":
    unittest.main()
