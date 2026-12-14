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
        self.assertEqual(validate(self.plan, strict=True), 500)
        doc = render(self.plan, strict=True)
        self.assertIn("| 40 | [423, 500)", doc)
        self.assertIn("- [0, 58)", doc)
        self.assertEqual(doc.count("**画面**"), 40)
        self.assertEqual(doc.count("**动作**"), 40)
        self.assertIn(self.plan["music"]["instrument"], doc)
        self.assertIn(self.plan["music"]["credit"], doc)
        self.assertIn("strong", doc)
        self.assertIn("light", doc)

    def test_strict_groups(self):
        base = dict(self.plan["shots"][0], accent="strong", frames=25)
        base.pop("caption_en", None)
        shots = [dict(base, caption="开场"),
                 dict(base, caption="正片", caption_en="Story", frames=10),
                 dict(base, caption="正片", caption_en="Story", frames=15),
                 dict(base, caption="结尾")]
        plan = dict(self.plan, fps=25, seconds=3, shots=shots)
        self.assertIn("- [25, 50) · 1.00 秒　正片 / Story", render(plan, strict=True))
        for key, value in (("caption_en", "Scene"), ("caption", "x"),
                           ("accent", "x"), ("caption_en", "中文")):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                bad = [shots[0], dict(shots[1], **{key: value}), *shots[2:]]
                validate(dict(plan, shots=bad), strict=True)
        del shots[1]["caption_en"], shots[2]["caption_en"]
        with self.assertRaisesRegex(ValueError, "caption_en"):
            validate(plan, strict=True)

    def test_missing_titles_and_music(self):
        for i in (0, 12, -1):
            with self.subTest(i=i), self.assertRaisesRegex(ValueError, "caption"):
                shots = [s.copy() for s in self.plan["shots"]]
                del shots[i]["caption"]
                validate(dict(self.plan, shots=shots), strict=True)
        for bad in (None, {}, dict(self.plan["music"], source="unknown")):
            with self.subTest(music=bad), self.assertRaisesRegex(ValueError, "music"):
                validate(dict(self.plan, music=bad), strict=True)

    def test_mini_example(self):
        text = (ROOT / "WORKFLOW.md").read_text(encoding="utf-8")
        mini = json.loads(text.split("```json")[1].split("```")[0])
        self.assertEqual(validate(mini), 100)
        self.assertIn("| 02 | [40, 100)", render(mini))
        with self.assertRaises(ValueError):
            validate(mini, strict=True)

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
