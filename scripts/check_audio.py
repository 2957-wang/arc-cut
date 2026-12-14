"""Estimate cut alignment from an isolated PCM transition stem, not a full mix."""
import argparse
import csv
import io
import json
import math
import sys
import wave
from pathlib import Path

if __package__:
    from .plan import validate
else:
    from plan import validate


def onset(wav, first, last):
    """Find the strongest rise between adjacent 8 ms RMS windows."""
    window = round(wav.getframerate() * .008)
    channels, width = wav.getnchannels(), wav.getsampwidth()
    begin = max(0, first - window)
    end = min(wav.getnframes(), last + window)
    wav.setpos(begin)
    buf = wav.readframes(end - begin)
    if len(buf) != (end - begin) * channels * width:
        raise ValueError("PCM 数据不完整")
    summed = [0]
    for pos in range(0, len(buf), width * channels):
        power = sum(int.from_bytes(buf[j:j+width], "little", signed=True)**2
                    for j in range(pos, pos + channels * width, width))
        summed.append(summed[-1] + power)
    scale = window * channels * (1 << (width * 8 - 1))**2
    best, index = .001, None
    for i in range(window, len(summed) - window):
        before = math.sqrt((summed[i] - summed[i-window]) / scale)
        after = math.sqrt((summed[i+window] - summed[i]) / scale)
        if after >= 1.4 * before and after - before >= best:
            best, index = after - before, begin + i
    return index


def measure(plan, path, tolerance=1):
    """Return per-cut onset offsets. Positive values are late."""
    total = validate(plan)
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("容差须为非负有限数")
    if len(plan["shots"]) < 2:
        raise ValueError("至少需要两个镜头")
    frames = [0]
    for shot in plan["shots"]:
        frames.append(frames[-1] + shot["frames"])
    fps, rows = plan["fps"], []
    with wave.open(str(path), "rb") as wav:
        rate = wav.getframerate()
        if (rate < 8000 or wav.getnchannels() not in (1, 2)
                or wav.getsampwidth() not in (2, 3, 4) or wav.getcomptype() != "NONE"):
            raise ValueError("需要至少 8 kHz、单声道或双声道、16/24/32 位整数 PCM WAV")
        if abs(wav.getnframes() - round(total * rate / fps)) > 1:
            raise ValueError("WAV 与计划长度不符")
        points = [round(f * rate / fps) for f in frames]
        radius = round(.12 * rate)
        for i, target in enumerate(points[1:-1], 1):
            # Disjoint regions prevent a single isolated hit satisfying two cuts.
            lo = max(target - radius, (points[i-1] + target + 1) // 2)
            hi = min(target + radius, (target + points[i+1] - 1) // 2)
            hit = onset(wav, lo, hi)
            accent = plan["shots"][i].get("accent")
            row = [i + 1, frames[i], accent if accent in ("strong", "light") else "",
                   round(frames[i] / fps, 6)]
            if hit is None:
                row.extend(["", "", "", "missing"])
            else:
                delta = (hit - target) / rate
                row.extend([round(hit / rate, 6), round(delta * 1000, 3),
                            round(delta * fps, 4),
                            "pass" if abs(delta * fps) <= tolerance else "off"])
            rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("stem", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="New CSV file")
    parser.add_argument("--tolerance-frames", type=float, default=1)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        rows = measure(plan, args.stem, args.tolerance_frames)
        report = io.StringIO(newline="")
        writer = csv.writer(report)
        writer.writerow(["shot", "frame", "accent", "cut_s", "onset_s",
                         "offset_ms", "offset_frames", "status"])
        writer.writerows(rows)
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="") as f:
                f.write(report.getvalue())
        else:
            sys.stdout.buffer.write(report.getvalue().encode("utf-8"))
    except (OSError, ValueError, EOFError, wave.Error) as exc:
        parser.error(str(exc) or "Invalid WAV file")
    passed = sum(row[-1] == "pass" for row in rows)
    print(f"Onsets within tolerance: {passed}/{len(rows)}. Check the final mix by ear.",
          file=sys.stderr)
    return int(passed != len(rows))


if __name__ == "__main__":
    sys.exit(main())
