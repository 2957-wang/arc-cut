---
name: arc-cut
description: 为文旅、酒店和产品短片设计圆弧匹配剪辑，安排分组中英题签、地方乐器转场、帧级切点与逐镜提示词。适用于从简报策划、按现有工程制作或排查文字缺失和卡点问题。Use for arc-based match cuts, bilingual titles and regional music cues.
---

# Arc Cut 0.2

先阅读同目录的 [WORKFLOW.md](WORKFLOW.md)。从用户要求判定本次交付范围。只做规划时输出文字和校验结论后停止。续做时优先核对现有工程、素材和授权，保留原件。

- 参照 [40 镜示例](examples/tea.json) 组织 `plan.json`，按主题重写分镜、题签和声音。地域片先核实乐器与当地的关联，区分演奏录音、采样与合成。
- 在项目独立输出目录中运行 `python "<技能目录>/scripts/plan.py" plan.json --strict -o shots.md`。按实际安装路径替换占位符。旧版或用户明确需要的无字、单语等变体可用普通模式，说明跳过的检查。
- 制作时可运行 `python "<技能目录>/scripts/subtitles.py" plan.json -o titles.ass` 导出排版，或将扩展名换成 `.srt`。按构图调整，合入成片。若已导出独立的转场主音干声，运行 `python "<技能目录>/scripts/check_audio.py" plan.json stem.wav -o report.csv`。听最终混音并逐组检查导出的画面。只报告实际验证过的内容。
- 仅能聊天时按工作流手算时间表。脚本负责整理和核对，生成、录音与视频合成依赖当前环境提供的工具。
