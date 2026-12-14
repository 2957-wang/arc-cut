import json
import unittest
from pathlib import Path

from scripts.subtitles import export, stamp


class CaptionsTest(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "examples/tea.json"
        self.plan = json.loads(path.read_text(encoding="utf8"))
        a = dict(self.plan["shots"][0], frames=24, caption="茶山", caption_en="TEA HILLS")
        b = dict(a, caption="归来")
        del b["caption_en"]
        self.plan.update(shots=[a, a, b], seconds=3, fps=24)

    def test_merge_and_time(self):
        srt = export(self.plan)
        self.assertEqual(srt.count(" --> "), 2)
        self.assertIn("00:00:00,000 --> 00:00:02,000\n茶山\nTEA HILLS\n\n", srt)
        self.assertTrue(srt.endswith("00:00:03,000\n归来\n\n"))
        self.assertEqual(stamp(24 * 3601 + 1, 24, False), "01:00:01,042")

    def test_ass_tracks(self):
        ass = export(self.plan, "ass", "SimSun")
        self.assertIn("Main,SimSun,", ass)
        self.assertEqual(ass.count("Dialogue:"), 3)
        self.assertIn(r"{\pos(960,343)}TEA HILLS", ass)
        self.assertIn("0:00:02.00,0:00:03.00,Main", ass)

    def test_empty_or_unsafe(self):
        with self.assertRaises(ValueError):
            export(self.plan, "ass", "Bad,Name")
        self.plan["shots"][0]["caption"] = r"{\fs1}茶"
        with self.assertRaises(ValueError):
            export(self.plan, "ass")
        for s in self.plan["shots"]:
            s.pop("caption", None)
        with self.assertRaises(ValueError):
            export(self.plan)
