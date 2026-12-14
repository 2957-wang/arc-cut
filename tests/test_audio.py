import tempfile
import unittest
import wave
from pathlib import Path

from scripts.check_audio import measure


class AudioTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "hits.wav"
        shot = dict(subject="a", edge="b", motion="c", link="d", sound="e", frames=25)
        self.plan = dict(title="a", style="b", arc="c", fps=25, seconds=3,
                         shots=[shot, shot, shot])

    def write_hits(self, hits, width=2, channels=1):
        # Place isolated test pulses in the last channel only.
        data = bytearray(24000 * channels * width)
        for sample, amp in hits:
            pos = (sample * channels + channels - 1) * width
            data[pos:pos+width] = (amp << (8 * width - 8)).to_bytes(width, "little")
        with wave.open(str(self.path), "wb") as wav:
            wav.setparams((channels, width, 8000, 0, "NONE", "NONE"))
            wav.writeframes(data)

    def test_frame_boundary(self):
        for width in (2, 3, 4):
            with self.subTest(width=width):
                self.write_hits([(7680, 60), (16321, 100)], width, 2)
                rows = measure(self.plan, self.path)
                self.assertEqual(rows[0][-3:], [-40, -1, "pass"])
                self.assertEqual(rows[1][-1], "off")
                self.assertEqual(measure(self.plan, self.path, 2)[1][-1], "pass")

    def test_loudest_and_missing(self):
        self.write_hits([(8000, 30), (8648, 110)])
        rows = measure(self.plan, self.path)
        self.assertEqual(rows[0][-3:], [81, 2.025, "off"])
        self.assertEqual(rows[1][-1], "missing")

    def test_invalid(self):
        self.write_hits([])
        with self.assertRaisesRegex(ValueError, "容差"):
            measure(self.plan, self.path, float("nan"))
        self.plan.update(shots=self.plan["shots"][:2], seconds=2)
        with self.assertRaisesRegex(ValueError, "长度"):
            measure(self.plan, self.path)
