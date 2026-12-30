# 视听 — 给 AI Agent 的本地「看视频 + 听声音」工具包

**中文** | [English](README.en.md)

> **甩来一条视频链接，剩下的「看」和「听」交给它。**
> 不用先找字幕，也不用自己拉到最后一秒。

## 一句话介绍

一套放在 Windows 本地的音视频分析工具：**给一个能访问的公开视频链接或本地文件**，用 `ffmpeg` 量测全片并抽帧、用 `faster-whisper` 在本地听写整条音轨，再把**画面、语音、时间戳**对齐成可核验的观看记录，让 AI Agent 不只看标题或字幕，而是能真正"过一遍"视频。

**打包日期**：2026-12-26 ｜ **运行环境**：Windows 10/11 x64 ｜ **位置**：示例目录 `D:\视听`（`bin\` 下的包装脚本会按自身位置推导包内路径）

---

## 实用场景（先看这里）

> **别人发来一条 30 分钟的视频，你只想要重点？把链接丢给 Agent，让它替你把「看」和「听」都做了。**

- 🎓 **公开课 / 讲座 / 教程太长，没时间从头看到尾**：先量测全片再抽关键帧配图，产出**带时间戳的章节脉络 + 知识点 + 关键 PPT/板书画面 + 逐句文案**，想回看哪段直接跳秒数。
- 🎬 **自媒体拉片、找爆点、做选题**：把一条视频拆成**开场钩子 → 转折 → 高潮 → 结尾**，逐段附时间点和原话；做竞品研究、二创脚本、选题素材库都有据可查。
- 🔍 **内容审核 / 事实核查 / 取证**：字幕说一套、画面显示另一套？**画面抽帧、语音转写、声学量测三路互校**，每个结论都能对回「第几秒的画面」或「哪句话」，不是模型拍脑袋。
- 🎮 **游戏攻略 / 软件教程 / 硬件评测**：满屏小字的配方、版本号、界面提示、参数表，**裁切放大读清**；长流程直接拆成「先做什么、再做什么、材料在哪、哪里容易翻车」。
- 🏢 **内部培训 / 会议录屏 / 采访素材**：本地 faster-whisper **离线听写，音频不出本机、不上传第三方**；敏感的录屏和内部资料也能安心变成带时间轴的文稿。
- 🗂️ **给视频建「可引用」索引**：输出 TXT / SRT / JSON + 关键帧图版，贴进笔记或 RAG 知识库，回看/检索时直接定位到原话和画面，不用重新翻视频。
- 🤖 **接进 Agent 自动化工作流**：`.cmd` 命令一行调用，取片 → 全片量测 → 抽帧读图 → 听写校对可以前后串联，适合批量做选题调研、竞品跟踪、内容日报、运营复盘。

**一句话适用范围**：只要有**可访问的公开视频链接**或**本地音视频文件**，就能用同一套流程分析；口播、课程、录屏、游戏实况、软件演示、评测、短视频都合适。

**平台不是边界，能不能取到原片才是**：包内预置了一键的 B 站公开视频匿名取流；其他站点可由 Agent 现场用通用下载器（如 yt-dlp）或解析公开分享页拿到完整音视频，再交给同一套本地工具分析。抖音公开分享链接已实测可行；YouTube 需网络可达并配合 `yt-dlp`（本机网络不通，尚未实测）。

**Windows 上的自动化**：`.cmd` 包装脚本可直接被 Agent 的 shell 调用，不需要 GUI，也不需要你守在电脑前反复拉进度条。

**不适合 / 目前做不到的**

- ⚠️ **不是任何链接都 100% 能取**：登录墙、私密、付费、DRM、直播、强反爬或地区限制的视频可能取不到；B 站 `b23.tv` 纯短链也需要先解析出 BV 号。内置 B 站匿名取流最高约 480p，高画质需登录态或外部下载器。
- ❌ **不是实时工具**：不支持直播、麦克风实时转写、实时字幕。
- ❌ **不登录、不碰付费内容**：大会员、付费/充电专属、私密、年龄限制等视频不在匿名能力范围内。
- ❌ **不是云服务或在线字幕翻译器**：没有云端 API、没有大模型推理；转写是本地 CPU 推理，长视频耗时明显（35 分钟视频的 small 模型转写约 7 分钟）。
- ❌ **不是剪辑/生成工具**：不产出、不修改视频，只做分析。
- ❌ **不是逐帧语义审片**：ffmpeg 会对全片所有帧做像素/运动量测，但真正"看"的是按时间戳采样的图版和关键帧；密集小字、太快的一闪而过镜头需要提高采样密度或给更高清的原片。

---

## 它解决什么问题

普通"喂字幕"只能知道视频里**说了什么**，不知道**画面实际显示什么**；普通"截图"又丢掉了语音和时间顺序。这个项目把两路证据放在同一条时间轴上：

1. **量测**：`ffmpeg` 逐帧扫描全片，找出切点、冻结、运动曲线和静音段——不耗视觉 token，先搞清全片结构。
2. **看图**：按量测结果生成总览图版、关键帧、局部放大图，读取画面内容和界面文字。
3. **听声音**：先做声学侦察判断有没有人声，再用本地 faster-whisper 转写，并做 VAD 对照/强制出字防幻觉。
4. **互校**：时间以量测为准，画面文字以放大的原帧为准，语音以声学量测 + ASR 交叉印证，最后才下结论。

## 核心组成

| 组件 | 作用 |
|---|---|
| `bin\vw.cmd` → `skills\video-watch-plus\vendor\vw.py` | 全片量测（probe）、采样计划（plan）、总览拼图（grid）、时序图（seq）、裁切放大（read）、报告（report） |
| `bin\audio-probe.cmd` | 声学侦察：判断音轨偏语音/音乐/静音，避免 Whisper 在纯 BGM 上"编台词" |
| `bin\transcribe.cmd` | 整轨本地转写，输出带时间戳的 TXT / SRT / JSON |
| `bin\asr-check.cmd` | 开/关 VAD 两组结果对照，检测转写幻觉 |
| `bin\fetch-bili.cmd` | 匿名取 B 站公开视频流为本地 mp4（≈480p，无重编码封装） |
| `bin\bili.cmd` | B 站 CLI（信息/字幕/热评等；状态隔离在包内，默认未登录） |
| `tools\video-watch\` | ffmpeg、ffprobe、ImageMagick、Python 3.12 venv、faster-whisper |
| `models\huggingface\` | 本地语音模型 `faster-whisper-small` 权重（约 464 MB） |

## 典型流程

以下以本包位于 `D:\视听` 为例：

```bat
:: 1) 来自 B 站公开视频（或跳过这步，直接用自己的本地视频）
D:\视听\bin\fetch-bili.cmd BV号 -o D:\clips\demo.mp4

:: 2) 看全片结构 + 总览图
D:\视听\bin\vw.cmd doctor
D:\视听\bin\vw.cmd probe D:\clips\demo.mp4 --out D:\clips\work
D:\视听\bin\vw.cmd plan D:\clips\work\timeline.json
D:\视听\bin\vw.cmd grid --media D:\clips\demo.mp4 --frames 25 --cols 5 --out D:\clips\work

:: 3) 听声音：声学判型 → 整轨转写 → 转写证伪
D:\视听\bin\audio-probe.cmd D:\clips\demo.mp4 --json D:\clips\work\audio_probe.json
D:\视听\bin\transcribe.cmd D:\clips\demo.mp4 --lang zh --srt --json --keep --out D:\clips\work\transcript
D:\视听\bin\asr-check.cmd D:\clips\demo.mp4 --model small --lang zh
```

> ⚠️ `transcribe` 默认「转完即焚」：成功后会把源媒体移入回收站并删除中间文稿。要保留源文件请一定加 `--keep`（同时保留生成的 txt/srt/json 与源媒体）。

更多子命令（`sheet / seq / read / report` 等）、规则与注意事项见 `skills\video-watch-plus\SKILL.md`；B 站 CLI 的完整命令见 `skills\bili-cli\references\commands.md`。

## 仓库版与完整离线包

- **Git 仓库只跟踪轻量文件**（脚本、配置、文档，共 44 个文件）：`.gitignore` 排除了模型权重、Python 运行时、venv、ffmpeg、ImageMagick 等大体积二进制，避免超过 GitHub 限制。
- 因此**新克隆的仓库不是开箱即用的完整离线包**：需要按 `requirements-video-watch.txt` / `requirements-bili-cli.txt` 重建 Python 环境，并自行准备 ffmpeg、ImageMagick 和模型；完整离线包（约 1.55 GB）目前不在本仓库内，可自行本地打包或另行通过 GitHub Releases 分发。
- 包装脚本按自身所在目录推导路径；改目录名/移动位置后，用 `bin\` 下的包装脚本调用即可。

## 隐私设计

- 仓库不含账号凭证、Cookie、登录二维码、审计/历史记录或任何个人媒体；`state/` 被 `.gitignore` 排除。
- `bin\bili.cmd` 的状态根目录隔离在包内 `state\bili-cli`，不会读写用户目录里的已有 B 站登录态。
- `bin\fetch-bili.cmd` 只访问公开匿名接口，不携带 Cookie。
- 听写包装脚本强制 `HF_HUB_OFFLINE=1` 并指向包内模型，**音频不上传、不联网**。
- ⚠️ 若自行在包内登录 B 站，凭证会生成在 `state/` 下——分享或上传仓库前务必确认它没有被带出去。

## 已知边界

- `faster-whisper-small` 中文口播够用，但专有名词/同音字会错，需要对照画面字幕或术语表校正；其他语言可用 `--lang auto`，准确率因语言而异。
- 转写默认「转完即焚」：成功后会把源媒体移入回收站并清理输出，要保留务必加 `--keep`。
- B 站匿名取流最高约 480p；高画质/会员内容需要登录态或外部下载器，且本项目不收集这些凭证。
- 第三方平台的取流方式不是固定接口，站点改版或风控随时可能导致失效；本项目最稳定的部分是拿到音视频之后的本地量测、抽帧、听写与互校流程。
- 抽帧是「覆盖率」与「单帧清晰度」的取舍；要读清楚界面小字，应针对具体时间点裁切放大或取更高清片源。
- 与原工具一致，`vw.py` 的 `gif` 和 `ocr` 可选子命令需要 `Pillow` / `RapidOCR`，本包 venv 未安装；不影响 `probe / plan / grid / seq / read / report` 及听写。

## 免责声明（重要）

- **仅限合法用途**：本项目用于合法的个人学习、研究、内容分析和技术交流。使用者应自行遵守所在地区法律法规、所访问平台的服务条款、robots 规则及社区规范，并对使用行为及后果负责。
- **请勿滥用**：不得利用本项目侵犯他人的著作权、隐私权、名誉权等合法权益；不得绕过登录墙、付费墙、地区限制、DRM 或其他访问控制；不得进行恶意、高频或规模化的抓取，不得下载、传播未经授权的内容。内置的 B 站匿名取流只面向公开可访问的视频，不代表对任何内容的使用授权。
- **版权归原权利人**：通过本项目下载、截取、转写或分析得到的音视频、画面、字幕、文案等，其权利仍属于原权利人。使用者应确保自己已取得必要授权，或使用行为符合法律规定的例外情形；不得将分析结果冒充为原创素材或用于侵权用途。
- **AI 结果可能有误**：转写、声学判定、抽帧读图、内容摘要等均由自动化工具生成，可能存在错字、遗漏、幻觉或误判，不能作为事实、法律或专业意见的保证；引用前请回看原片与原始证据。
- **第三方服务不保证可用**：抓取、转写等功能依赖的第三方接口、网站规则或模型可能随时变更、限流或失效；本项目与所提及的平台及第三方无隶属、合作或背书关系，亦不保证其合法性、准确性或长期可用性。
- **按“现状”提供**：本软件及相关文档按“现状”（AS IS）提供，不附带任何明示或默示的担保，包括但不限于适销性、特定用途适用性、准确性及不侵权。在法律允许的最大范围内，作者不对因使用或无法使用本项目造成的任何直接、间接、附带、特殊或后果性损失承担责任。
- **使用即视为理解**：一旦使用本项目，即表示你已阅读、理解并接受上述说明；如不同意，请立即停止使用。

---

## 目录速览

```text
D:\视听\
├─ README.md                 中文说明（本文件）
├─ README.en.md              英文说明
├─ requirements-*.txt        两套 Python 环境的依赖清单
├─ bin\                      启动包装脚本（vw / audio-probe / transcribe / asr-check / fetch-bili / bili）
├─ config\vw.config.json     默认留空，路径由 bin\_env.cmd 动态注入
├─ fonts\consola.ttf         图版标注字体
├─ models\                   faster-whisper small 权重（约 464 MB）
├─ runtime\                  Python 3.12.14 / 3.14.8 基础运行时
├─ skills\                   video-watch-plus / transcribe / bili-cli 的脚本与文档
├─ tools\video-watch\        venv、ffmpeg/ffprobe、ImageMagick、transcribe.py
├─ tools\bili-cli\venv314\   bili-agent、bilibili-api-python
└─ state\                    运行后才会创建；bili-cli 隔离状态（默认不存在）
```

`bin\_env.cmd` 会在当前进程设置 `SIGHT_HOME`、`VW_CONFIG`、`VW_FFMPEG`、`VW_FFPROBE`、`VW_MAGICK`、`VW_FONT`、`BILI_CLI_HOME`、`HF_HOME`、`HF_HUB_OFFLINE=1`、`HF_HUB_DISABLE_XET=1`、`PYTHONIOENCODING=utf-8`，并把包内 ffmpeg / ImageMagick / 两个 venv 的 Scripts 加到 `PATH` 前面。

- 两个 `venv\pyvenv.cfg` 已指向 `runtime\python312` / `runtime\python314`；调用包内 `venv\Scripts\python.exe` 时实际使用的是包内运行时。
- `transcribe.py` 优先读取包内 `config` / `ffmpeg` / `models`；`skills\video-watch-plus\vendor\vw.py` 为上游代码加上两处 Windows 兼容修补（见 `patches\vw-windows-fixes.patch`）。
- 本包新增 `bin\fetch-bili.cmd` / `bin\fetch_bili_video.py`（匿名取 B 站公开视频流，不读取账号）。

## 打包时的实测记录（2026-12-26）

- `bin\vw.cmd doctor`：ffmpeg / ffprobe / magick / font / numpy / faster-whisper 全部通过，必需项就绪。
- `bin\transcribe.cmd`（离线、`HF_HUB_OFFLINE=1`）：样例中文语音正确转写并生成 txt/srt/json；证明包内模型可用。
- `bin\audio-probe.cmd`：成功输出声学 JSON；`bin\asr-check.cmd`：VAD 对照正常，判定「转写可信」。
- `bin\vw.cmd probe` / `grid`：用样例视频正常产出 `timeline.json` 与 3×3 图版。
- `bin\fetch-bili.cmd`：匿名拉取一段 580 秒公开视频，产出 852×480 H.264 + AAC mp4（约 68 MB）；随后 `bin\vw.cmd probe` 对全片 17,398 帧量测成功（实际耗时约 19 秒）。
- 另外用本包对一条 35 分 25 秒的公开抖音视频做过完整本地分析（全片 62,263 帧量测 + 6×6 总览图 + 60 张关键帧 + 813 段本地听写）；抖音取流为当次手工解析公开分享页，不在包内脚本中。

## 第三方许可

- video-watch-plus / vw.py：MIT，见 `skills\video-watch-plus\vendor\LICENSE.video-watch` 与 `skills\video-watch-plus\LICENSE`；
- FFmpeg：GPL 构建，见包内 `tools\video-watch\ffmpeg-master-latest-win64-gpl\LICENSE.txt`；
- ImageMagick：见 `tools\video-watch\ImageMagick\LICENSE.txt`；
- faster-whisper small 权重：Systran（MIT，模型卡）。
