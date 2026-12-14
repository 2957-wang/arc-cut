# Arc Cut 0.2 · 弧线短片工作流

从山脊切到叶背，再切到茶杯边缘。画面里的物体在换，轮廓留在原地。让一组中英题签跨过几个镜头，用一件地方乐器标出轻重不同的切点。

A portable graphic match-cut workflow for AI assistants. Plan bilingual titles and regional music cues, then check transition attacks against a frame-accurate edit list.

[通用工作流](WORKFLOW.md) · [Codex Skill](SKILL.md) · [原创 40 镜示例](examples/tea.json) · [MIT](LICENSE)

## 一分钟开始

**普通聊天**　上传 [WORKFLOW.md](WORKFLOW.md) 或粘贴全文，再发下面这句话。只需文本能力即可策划。换模型时带上工作流与 `plan.json`。

> 为山东一家海边旅店策划 20 秒短片。用海面、屋瓦、草帽和瓷盘串起一个人从赶路到坐下来吃早餐的故事。设计中英题签和有地方特色的拨弦声，交付完整 plan.json 和逐镜剪辑表，只做规划。

**Codex**　将本仓库放进个人技能目录下的 `arc-cut` 文件夹。默认目录可用以下命令，若设置了 CODEX_HOME，改用对应的 skills 目录。

```sh
git clone https://github.com/2957-wang/arc-cut.git ~/.codex/skills/arc-cut
```

Windows PowerShell 可用以下命令。

```powershell
git clone https://github.com/2957-wang/arc-cut.git "$HOME\.codex\skills\arc-cut"
```

在新会话中调用，或让助手直接阅读项目中的 `SKILL.md` 和 `WORKFLOW.md`。

> 用 $arc-cut 策划一支 12 秒竖屏短片。从山脊切到早餐碗，用 8 个镜头，给出分组题签和逐镜节奏，只做规划。

有制作工具、分镜与可用音源时，可以继续。

> 用 $arc-cut 继续当前 plan.json，制作成片。保留原件，先试听一段转场，再把题签合入画面。交付 MP4、音源说明和切点复核结果，列出未验证项。

## 0.2 版的变化

| 变化 | 在 [《一盏春山》](examples/tea.json) 中的用法 |
| --- | --- |
| 开场、正文与落版分别编排 | 片头两镜共用 58 帧，快切段跨镜显示中英题签，最后一句保留 3.08 秒 |
| 导出字幕轨 | 合并相邻重复题签，生成适合继续编辑的 SRT 或双行排版的 ASS |
| 为地域选择主奏，标明音源 | 选用与鲁南有渊源的[柳琴](https://wgxj.linyi.gov.cn/info/1013/31579.htm)来表现山东茶园。计划中的采样待选，仓库未附录音 |
| 检查实际起音 | 40 镜先排轻重，再拿独立转场轨逐个核对 39 个切点，最终回听混音 |

## 本地校验

在仓库根目录使用 Python 3.9+，以下命令只依赖标准库。Windows 也可将 `python` 换成 `py`。

```sh
python scripts/plan.py examples/tea.json --strict -o shots.md
python -m unittest discover -s tests -v
```

[分镜脚本](scripts/plan.py) 检查镜头长度和总帧数，导出剪辑表、题签时间和逐镜提示词。`--strict` 额外检查分组题签、正文双语、轻重音和音源字段。省略 `-o` 可在终端查看。旧版、纯画面或单语方案可省略 `--strict`。字段和可复制示例见 [工作流第 4 步](WORKFLOW.md)。

### 从文字到画面

用 [字幕脚本](scripts/subtitles.py) 生成独立轨道。两个命令分别输出纯文字和横屏排版，按需选择。给 ASS 指定本机有中文字形的字体族名。换用竖屏或主体移动时，在剪辑软件中调整字号和位置。输出文件已存在时，脚本会停止写入。

```sh
python scripts/subtitles.py examples/tea.json -o titles.srt
python scripts/subtitles.py examples/tea.json --font KaiTi -o titles.ass
```

如果已经做好与分镜等长的无字画面 `picture.mp4` 和完整混音 `score.wav`，可在同一目录用带 libass 的 FFmpeg 把题签合入视频。

```sh
ffmpeg -n -i picture.mp4 -i score.wav -vf "ass=titles.ass" -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart final.mp4
```

这条命令采用第二个输入的声音。导出后检查片头、每组正文和片尾，尤其留意字体替换、对比度和遮挡。

### 听感与切点

完成配乐后，提供自己的计划文件与独立转场声轨。

```sh
python scripts/check_audio.py plan.json stem.wav --tolerance-frames 1 -o report.csv
```

[起音检查脚本](scripts/check_audio.py) 读取与计划等长的整数 PCM WAV，支持 16、24、32 位，单声道或立体声，采样率至少 8 kHz。只送入转场主音干声。脚本从第二镜开始估算各切点附近的突出起音，默认容差为一帧。退出码 0 表示通过，1 表示有切点需要复核，2 表示输入或执行错误。

连拨、混响或弱起可能影响估算。脚本无法鉴定乐器、授权或音色质量。生成素材、录音、混音和视频渲染由宿主环境完成。最终检查要在导出的成片中确认题签可见、主音清楚。

## 许可

仓库内的代码、工作流与原创示例按 [MIT](LICENSE) 开源。外部照片、字体、音乐和采样各自的使用范围需单独确认。
