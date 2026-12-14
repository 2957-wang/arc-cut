"""Check an Arc Cut plan and export Markdown. No media or network access."""
import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path


def required_text(row, keys, where):
    if not isinstance(row, dict):
        raise ValueError(f"{where} 应为 JSON 对象")
    for key in keys:
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"{where} 的 {key} 须为非空文本")


def caption_groups(shots):
    """Merge repeated bilingual title pairs, never bridging a blank shot."""
    groups = []
    start = 0
    for shot in shots:
        end = start + shot["frames"]
        pair = (shot.get("caption", ""), shot.get("caption_en", ""))
        if pair[0]:
            if groups and groups[-1][1] == start and groups[-1][2] == pair:
                groups[-1][1] = end
            else:
                groups.append([start, end, pair])
        start = end
    return groups


def validate_design(plan):
    music = plan.get("music")
    required_text(music, ("region", "instrument", "source", "credit"), "music")
    if music["source"] not in ("recording", "sample", "model", "pending"):
        raise ValueError("music.source 仅支持 recording / sample / model / pending")
    for i, shot in enumerate(plan["shots"], 1):
        required_text(shot, ("caption", "accent"), f"镜 {i}")
        if not re.search(r"[\u3400-\u9fff]", shot["caption"]):
            raise ValueError(f"镜 {i} 的 caption 须含中文")
        if shot["accent"] not in ("strong", "light"):
            raise ValueError(f"镜 {i} 的 accent 仅支持 strong / light")
        if "caption_en" in shot:
            required_text(shot, ("caption_en",), f"镜 {i}")
            if not re.search("[a-zA-Z]", shot["caption_en"]):
                raise ValueError(f"镜 {i} 的 caption_en 须含英文字母")
    groups = caption_groups(plan["shots"])
    if len(groups) < 3:
        raise ValueError("至少需要开场、正文、片尾三组题签")
    for i, (start, end, (_, english)) in enumerate(groups, 1):
        if 1 < i < len(groups) and not english:
            raise ValueError(f"正文题签第 {i} 组缺少 caption_en")
        if end - start < plan["fps"]:
            raise ValueError(f"题签第 {i} 组不足 1 秒，请跨镜沿用相同中英文")


def validate(plan, strict=False):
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
    if strict:
        validate_design(plan)
    return total


def render(plan, strict=False):
    total = validate(plan, strict=strict)
    fps, shots = plan["fps"], plan["shots"]
    lines = [
        f"# {plan['title']} · 剪辑与提示词",
        "",
        f"{len(shots)} 镜 / {total} 帧 / {fps} fps / {plan['seconds']} 秒",
        "",
        "帧区间含起点、不含终点。秒数为近似值。声音均为设计建议。字幕单独叠加。",
        "",
    ]
    music = plan.get("music")
    if isinstance(music, dict):
        lines.extend([
            f"**地方乐器**　{music.get('region', '')} · {music.get('instrument', '')}",
            "",
            f"**音源**　{music.get('source', '')} · {music.get('credit', '')}",
            "",
        ])
    lines.extend([
        "| 镜号 | 帧区间 | 时间 (s) | 承接 | 声音 | 强弱 |",
        "| --- | --- | --- | --- | --- | --- |",
    ])
    prompts = []
    start = 0
    for i, shot in enumerate(shots, 1):
        end = start + shot["frames"]
        cells = (f"{i:02}", f"[{start}, {end})", f"{start/fps:.3f}–{end/fps:.3f}",
                 shot["link"], shot["sound"], str(shot.get("accent", "—")))
        lines.append("| " + " | ".join(" ".join(c.splitlines()).replace("|", r"\|")
                                       for c in cells) + " |")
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
    captions = caption_groups(shots)
    if not captions:
        lines.append("无字幕。")
    for a, b, (caption, english) in captions:
        title = f"{caption} / {english}" if english else caption
        lines.append(f"- [{a}, {b}) · {(b-a)/fps:.2f} 秒　{title}")
    return "\n".join(lines + ["", "## 逐镜提示词", ""] + prompts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--strict", action="store_true",
                        help="Require grouped titles, local instrument, source and accents")
    parser.add_argument("-o", "--output", type=Path, help="New Markdown file")
    args = parser.parse_args()
    try:
        data = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        doc = render(data, strict=args.strict)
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
