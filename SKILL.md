---
name: arc-cut
description: 为城市、酒店、产品和人文主题设计以圆弧轮廓衔接的短片。适用于图形匹配剪辑、统一构图的宣传片分镜、卡点节奏与逐镜生成提示词，或按已有方案继续制作。Use for arc-based graphic match cuts and frame-accurate promo storyboards.
---

# Arc Cut

先阅读同目录的 [WORKFLOW.md](WORKFLOW.md)。以用户的最新要求确定主题、时长、画幅和本轮交付阶段。用户只要求方案时，在文本交付后停止。

- 需要完整示范时，参考 [茶主题 40 镜](examples/tea.json)。借用轮廓衔接与节奏分组，按新主题重写主体、动作、声音和落版。
- 可以运行 Python 时，在用户项目的独立输出目录保存 `plan.json`，用 `python <本技能目录>/scripts/plan.py plan.json -o shots.md` 校验并导出。已有输出文件时改用新名称。仅能对话时按工作流手算帧数，标注哪些检查未执行。
- 用户要求实际制作时，先读取已有的计划和素材记录，检查当前工具，再按工作流的制作阶段继续。脚本只整理文本。不要把计划、拟用素材或示例参数描述为已经完成的渲染。
