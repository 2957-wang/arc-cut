"""Export timed SRT or styled ASS from an Arc Cut shot list, without media access."""
import argparse
import json
from pathlib import Path

if __package__:
    from .plan import caption_groups, validate
else:
    from plan import caption_groups, validate


def stamp(frame, fps, ass):
    unit = 100 if ass else 1000
    total = (2 * frame * unit + fps) // (2 * fps)
    minutes, rem = divmod(total, 60 * unit)
    hours, minutes = divmod(minutes, 60)
    seconds, fraction = divmod(rem, unit)
    if ass:
        return f"{hours}:{minutes:02}:{seconds:02}.{fraction:02}"
    return f"{hours:02}:{minutes:02}:{seconds:02},{fraction:03}"


def header(font):
    if not font.strip() or any(c in font for c in ",\r\n"):
        raise ValueError("字体名不能为空或含逗号、换行")
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{font},95,&H00DEFAFF,&H00DEFAFF,&H401D2212,&H80141A11,0,0,0,0,100,100,6,0,1,2.5,1,5,50,50,0,1
Style: Latin,Times New Roman,37,&H00DEFAFF,&H00DEFAFF,&H301D2212,&H80141A11,0,0,0,0,100,100,3,0,1,1.6,1,5,50,50,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""


def export(data, kind="srt", font="KaiTi"):
    validate(data)
    groups = caption_groups(data["shots"])
    if not groups:
        raise ValueError("没有题签，请检查 caption")
    if kind not in ("srt", "ass"):
        raise ValueError("输出文件须为 .srt 或 .ass")
    ass = kind == "ass"
    result = [header(font)] if ass else []
    for i, (a, b, (cn, en)) in enumerate(groups, 1):
        start, end = (stamp(t, data["fps"], ass) for t in (a, b))
        if start == end:
            raise ValueError(f"第 {i} 组短于当前格式的时间精度")
        for line in (cn, en):
            if not isinstance(line, str) or any(c in line for c in "\r\n"):
                raise ValueError(f"第 {i} 组请将每种语言填为单行字符串")
        if ass:
            for style, text, y in (("Main", cn, 265), ("Latin", en, 343)):
                if text:
                    if any(c in text for c in r"\{}"):
                        raise ValueError("ASS 文案请避免反斜线与花括号")
                    result.append(f"Dialogue: 0,{start},{end},{style},,0,0,0,,"
                                  f"{{\\pos(960,{y})}}{text}")
        else:
            result.extend([str(i), f"{start} --> {end}", cn])
            if en:
                result.append(en)
            result.append("")
    return "\n".join(result) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--font", default="KaiTi", help="Chinese font family for ASS")
    args = parser.parse_args()
    try:
        data = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        doc = export(data, args.output.suffix[1:].lower(), args.font)
        with args.output.open("x", encoding="utf-8-sig") as f:
            f.write(doc)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
