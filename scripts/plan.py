"""Check an Arc Cut plan and export Markdown. No media or network access."""
import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path


def required_text(row, keys, where):
    if not isinstance(row, dict):
        raise ValueError(f"{where} 应为 JSON 对象")
    for key in keys:
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"{where} 的 {key} 须为非空文本")


def validate(plan):
    required_text(plan, ("title", "style", "arc"), "计划")
    fps, seconds = plan.get("fps"), plan.get("seconds")
    if type(fps) is not int or fps < 1:
        raise ValueError("fps 须为正整数")
    if type(seconds) not in (int, float) or not 0 < seconds < float("inf"):
        raise ValueError("seconds 须为正数")
    expected = Fraction(str(seconds)) * fps
    if expected.denominator != 1:
        raise ValueError("seconds × fps 须为整数帧")
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("shots 须为非空数组")
    total = 0
    for i, shot in enumerate(shots, 1):
        required_text(shot, ("subject", "edge", "motion", "sound", "link"), f"镜 {i}")
        if type(shot.get("frames")) is not int or shot["frames"] < 1:
            raise ValueError(f"镜 {i} 的 frames 须为正整数")
        if "caption" in shot:
            required_text(shot, ("caption",), f"镜 {i}")
        total += shot["frames"]
    if total != expected:
        raise ValueError(f"总长不符，当前 {total} 帧，目标 {expected} 帧")
    return total


def render(plan):
    total = validate(plan)
    fps, shots = plan["fps"], plan["shots"]
    lines = [
        f"# {plan['title']} · 剪辑与提示词",
        "",
        f"{len(shots)} 镜 / {total} 帧 / {fps} fps / {plan['seconds']} 秒",
        "",
        "帧区间含起点、不含终点。秒数为近似值。声音均为设计建议。字幕单独叠加。",
        "",
        "| 镜号 | 帧区间 | 时间 (s) | 承接 | 声音 |",
        "| --- | --- | --- | --- | --- |",
    ]
    captions, prompts = [], []
    start = 0
    for i, shot in enumerate(shots, 1):
        end = start + shot["frames"]
        cells = (f"{i:02}", f"[{start}, {end})", f"{start/fps:.3f}–{end/fps:.3f}",
                 shot["link"], shot["sound"])
        lines.append("| " + " | ".join(" ".join(c.splitlines()).replace("|", r"\|")
                                       for c in cells) + " |")
        caption = shot.get("caption")
        if caption:
            if captions and captions[-1][2] == caption and captions[-1][1] == start:
                captions[-1][1] = end
            else:
                captions.append([start, end, caption])
        prompts.extend([
            f"### {i:02} · {shot['subject']} · {shot['frames']} 帧",
            "",
            f"**画面**　{plan['style']}。{shot['subject']}。"
            f"以{shot['edge']}承接弧线。{plan['arc']}。上方留白，无文字、标志或辅助线。",
            "",
            f"**动作**　{shot['motion']}。切点处保持{shot['edge']}与参考弧对齐。",
            "",
        ])
        start = end
    lines.extend(["", "## 字幕轨", ""])
    if not captions:
        lines.append("无字幕。")
    for a, b, caption in captions:
        lines.append(f"- [{a}, {b}) · {(b-a)/fps:.2f} 秒　{caption}")
    return "\n".join(lines + ["", "## 逐镜提示词", ""] + prompts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="New Markdown file")
    args = parser.parse_args()
    try:
        data = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        doc = render(data)
        if args.output:
            with args.output.open("x", encoding="utf-8") as f:
                f.write(doc)
            print(f"OK: {len(data['shots'])} shots / {validate(data)} frames")
        else:
            sys.stdout.buffer.write(doc.encode("utf-8"))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
