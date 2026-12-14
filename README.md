# Arc Cut · 弧线短片工作流

**用一条弧线串起一部短片。** 从山脊切到叶背，再切到茶杯边缘。主体在换，观众的视线留在原地。

A portable graphic match-cut workflow for AI assistants. Plan an original short film with a shared contour, shot prompts and a frame-accurate edit list. No API key required for planning.

[通用工作流](WORKFLOW.md) · [Codex Skill](SKILL.md) · [原创 40 镜示例](examples/tea.json) · [MIT](LICENSE)

## 一分钟开始

**在普通聊天里**，上传 [WORKFLOW.md](WORKFLOW.md) 或粘贴全文，再发这一句。能处理文本的助手即可完成策划。需要把方案交给另一个 AI 时，连同工作流一起传递 `plan.json`。

> 按 Arc Cut 给一家海边旅店策划 20 秒短片。用海面、屋瓦、草帽和瓷盘的弧线，讲一个人从赶路到坐下来吃早餐的故事。请交付完整 plan.json 和逐镜剪辑表，只做规划。

**在 Codex 里**，将本仓库放进个人技能目录下的 `arc-cut` 文件夹。已安装的用户可直接使用下一段示例。默认目录的安装命令如下，若设置了 CODEX_HOME，请改用对应的 skills 目录。

```sh
git clone https://github.com/2957-wang/arc-cut.git ~/.codex/skills/arc-cut
```

Windows PowerShell 可用以下命令。

```powershell
git clone https://github.com/2957-wang/arc-cut.git "$HOME\.codex\skills\arc-cut"
```

新会话中调用，或直接让助手阅读项目中的 `SKILL.md` 和 `WORKFLOW.md`。

> 用 $arc-cut 为山间民宿做一支 12 秒竖屏短片的方案。用 8 个镜头，从山脊切到早餐碗。把分镜和逐镜提示词保存到项目里，不生成素材。

已有分镜且准备制作时，可继续这样说。

> 用 $arc-cut 继续当前 plan.json，开始制作成片。先检查可用工具和素材，复用已验收的镜头。只使用已授权的素材和预算，交付实际完成的文件并列出缺口。

## 从一个画面到一张剪辑表

[《一盏春山》](examples/tea.json) 是一份原创文字分镜。它用同一条上凸轮廓，把采茶、制茶和等人喝茶连在一起。下表选取几个切点，具体秒数以帧表为准。

| 镜号 | 画面 | 切换理由 |
| --- | --- | --- |
| 01 → 02 → 03 | 山脊 → 日轮 → 露珠 | 轮廓相接，亮点从远景缩到微距 |
| 07 → 08 | 帽檐 → 茶篓 | 一种竹编纹理连接两个物件 |
| 33 → 34 → 35 | 茶杯 → 空椅 → 竹笠 | 从茶桌切到来客，用藤编和竹编衔接 |
| 40 | 茶汤映出山影 | 回到片头，给最后一句留出 3.08 秒 |

## 可选的本地工具

在仓库根目录使用 Python 3.9+，仅依赖标准库。Windows 也可以将 `python` 换为 `py`。

```sh
python scripts/plan.py examples/tea.json -o shots.md
python -m unittest discover -s tests -v
```

将示例路径替换为自己的 `plan.json` 即可。省略 `-o` 会输出到终端，指定的文件已存在时会停止。字段说明与可直接修改的两镜模板见 [WORKFLOW.md 第 4 步](WORKFLOW.md)。

- 校验正整数帧率、镜头帧数、必填文本和总时长。自动计算连续的起止帧，合并连续重复的字幕。
- 导出 Markdown 表格、字幕区间、逐镜画面和动作提示词。每一镜的内容由你或 AI 编写。
- 0.1 版聚焦策划与交接。脚本不调用生成服务，不分析音频，不渲染视频。实际制作需要宿主环境具备相应工具。画面是否对齐、音乐是否同步要在有素材后检查。

## 许可

仓库内的代码、工作流与原创示例按 [MIT](LICENSE) 开源。使用外部照片、字体、音乐和品牌素材时，请另行确认它们的使用范围。
