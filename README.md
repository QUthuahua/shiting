# D:\视听 — 本地「完整看视频 + 听声音」自包含工具包

本目录是一套离线可用的本地视频分析工具：用 `ffmpeg` 量测/抽全片帧、用 `ImageMagick` 拼图裁切、用 `faster-whisper` 在本地转写音轨、用 `bilibili_api` 匿名取公开视频流。

**打包日期**：2026-12-26  
**位置假设**：本目录位于 `D:\视听`。启动脚本按自身位置推导包内路径，通常不依赖当前工作目录。

---

## 隐私说明（重要）

本包**只含软件、公开脚本和模型权重，不含任何个人账号或历史数据**，具体未包含：

- B 站登录凭证、Cookie、SESSDATA、设备/登录二维码等账号文件；
- B 站操作审计日志、已读/已看记录、限流记录；
- 任何历史缓存视频、抽帧缓存、搜索结果、个人主页数据；
- 任何个人文档或此前生成的视频总结。

另外：

- `bin\bili.cmd` 把 CLI 状态根目录设为本包的 `state\bili-cli`（环境变量 `BILI_CLI_HOME`），**不会读取或写入原用户目录的账号状态**；它默认是未登录状态。
- `bin\fetch-bili.cmd` 只调用公开的匿名接口取流，**不携带任何凭证 Cookie**。
- 本地听写使用包内模型，包装脚本设置 `HF_HUB_OFFLINE=1` 并指向包内 `models\huggingface`，不联网、不上传音频。

---

## 快速上手

所有包装脚本都在 `bin\` 下，`.cmd` 请在 `cmd.exe` 里运行（PowerShell 可直接写 `& 'D:\视听\bin\...'`）。

### 1. 打开链接 → 本地 mp4（匿名，最高 480p）

```bat
D:\视听\bin\fetch-bili.cmd BV号或链接 -o D:\clips\demo.mp4
```

- 只用包内 `bilibili_api` + `ffmpeg`，匿名访问，最高约 480p，无重编码快速封装（音视频流 copy）。
- 整段 9 分 40 秒的视频约 68 MB；公开视频的元数据、流地址可匿名获取。
- `bili-cli` 的某些接口（如字幕、部分 HD 抽帧）需要登录；本包不拷贝账号，因此未登录时会返回 `not_logged_in`。需要时请你在本包隔离的 `state\bili-cli` 里自行登录，凭证不会出现在交付包中。

### 2. 看全片（量测 + 图版）

```bat
D:\视听\bin\vw.cmd doctor
D:\视听\bin\vw.cmd probe D:\clips\demo.mp4 --out D:\clips\work
D:\视听\bin\vw.cmd plan D:\clips\work\timeline.json
D:\视听\bin\vw.cmd grid --media D:\clips\demo.mp4 --frames 25 --cols 5 --out D:\clips\work
```

其他子命令（`seq / read / sheet / report` 等）和规则见 `skills\video-watch-plus\SKILL.md`。核心原则：ffmpeg 对全片逐帧量测，人/模型只看采样后的图版与关键帧，小字要裁切放大后再读。

### 3. 听声音（先声学判型，再本地转写，再证伪）

```bat
D:\视听\bin\audio-probe.cmd D:\clips\demo.mp4 --json D:\clips\work\audio_probe.json
D:\视听\bin\transcribe.cmd D:\clips\demo.mp4 --lang zh --srt --json --keep --out D:\clips\work\transcript
D:\视听\bin\asr-check.cmd D:\clips\demo.mp4 --model small --lang zh
```

> ⚠️ `transcribe` 默认「转完即焚」：成功后会把源媒体移入回收站并删除中间文稿。要保留源文件请一定加 `--keep`（或先复制一份）。`--keep` 同时保留生成的 txt/srt/json 与源媒体。

### 4. B 站 CLI（可选，隔离状态）

```bat
D:\视听\bin\bili.cmd --help
D:\视听\bin\bili.cmd video info BV号
```

本包装的账号状态目录固定为 `D:\视听\state\bili-cli`，当前为空（未登录）。公开 `video info` 可匿名使用；需登录的命令请在知晓隐私影响后自行在隔离目录登录。

---

## 目录结构

```text
D:\视听\
├─ README.md                       本文件
├─ bin\
│  ├─ _env.cmd                     统一设置包内路径/环境变量（其余脚本都先调用它）
│  ├─ vw.cmd                       → skills\video-watch-plus\vendor\vw.py
│  ├─ audio-probe.cmd              → scripts\audio_probe.py（声学侦察）
│  ├─ asr-check.cmd                → scripts\asr_hallucination_check.py（转写证伪）
│  ├─ transcribe.cmd               → tools\video-watch\transcribe.py（整轨转写）
│  ├─ bili.cmd                     → 隔离状态的 bili CLI
│  ├─ fetch-bili.cmd               → 本包新增：匿名下载公开 B 站视频为 mp4
│  └─ fetch_bili_video.py          本包新增：下载器实现（bilibili_api + ffmpeg）
├─ config\
│  └─ vw.config.json               指向包内 ffmpeg / ffprobe / magick / 字体
├─ fonts\
│  └─ consola.ttf                  图版标注字体
├─ models\huggingface\hub\
│  └─ models--Systran--faster-whisper-small\   本地语音模型权重（约 464 MB）
├─ runtime\
│  ├─ python312\                   video-watch venv 的基础 Python 3.12.14（含标准库）
│  └─ python314\                   bili-cli venv 的基础 Python 3.14.8
├─ skills\
│  ├─ video-watch-plus\            核心看片脚本、文档、许可证
│  ├─ transcribe\                  转写说明文档
│  └─ bili-cli\                    B 站 CLI 说明文档
├─ tools\
│  ├─ video-watch\
│  │  ├─ venv\                     Python 3.12 环境：faster-whisper 1.2.1、av 18.1.1、ctranslate2、onnxruntime、numpy 等
│  │  ├─ transcribe.py             整轨转写主脚本
│  │  ├─ transcribe.cmd            兼容入口（转发到 bin\transcribe.cmd）
│  │  ├─ ffmpeg-master-latest-win64-gpl\bin\   ffmpeg.exe / ffprobe.exe
│  │  └─ ImageMagick\              ImageMagick 7（magick.exe 等）
│  └─ bili-cli\
│     └─ venv314\                  Python 3.14 环境：bili-agent 1.1.2、bilibili-api-python 17.4.2 等
└─ state\                         运行后才会创建；bili-cli 隔离状态（交付时为空/不存在）
```

`bin\_env.cmd` 会在当前进程设置：`VW_CONFIG`、`VW_FFMPEG`、`VW_FFPROBE`、`VW_MAGICK`、`VW_FONT`、`BILI_CLI_HOME`、`HF_HOME`、`HF_HUB_OFFLINE=1`、`HF_HUB_DISABLE_XET=1`、`PYTHONIOENCODING=utf-8`，并把包内 ffmpeg / ImageMagick / 两个 venv 的 Scripts 加到 `PATH` 前面。

---

## 包内文件的来源与适配说明

- `tools\video-watch`、`tools\bili-cli\venv314`、`runtime\python312`、`runtime\python314`、语音模型、字体：从本机原安装位置复制到本包。
- 两个 `venv\pyvenv.cfg` 已改指向本包的 `runtime\python312` / `runtime\python314`；调用包内 `venv\Scripts\python.exe` 时实际使用的是包内运行时。
- `skills\*` 保留原脚本与许可文件；`transcribe.cmd` 包内副本改为包内启动包装，`transcribe.py` 优先读取包内 `config` / `ffmpeg` / `models`。
- 本包**新增** `bin\fetch-bili.cmd` / `bin\fetch_bili_video.py`（原先只有零散依赖、没有整片下载脚本）。它匿名取流、只下载公开视频页，不读取账号。
- 与原工具一致，`vw.py` 的 `gif` 和 `ocr` 可选子命令需要 `Pillow` / `RapidOCR`，本包 venv 未安装；不影响 `probe / plan / grid / seq / read / report` 及听写。
- 可移植性：`bin\*.cmd` 用 `%~dp0` 自动推导路径，`config\vw.config.json` 留空由环境变量动态注入，移动目录后无需改配置。
- GitHub 上传说明：`.gitignore` 已忽略 `state/`（防止误提交账号凭证）、媒体/临时输出文件，以及超过 GitHub 单文件 100 MB 限制的本地运行时/模型/`ffmpeg`/`ImageMagick` 目录；如需在克隆仓库后重建环境，可运行 `skills\video-watch-plus\scripts\setup-windows.ps1` 并用 `requirements-video-watch.txt`、`requirements-bili-cli.txt` 安装 Python 依赖（完整离线包建议通过 GitHub Releases 压缩包分发）。

---

## 打包时的实测记录（2026-12-26）

- `bin\vw.cmd doctor`：ffmpeg / ffprobe / magick / font / numpy / faster-whisper 全部通过，必需项就绪。
- `bin\transcribe.cmd`（离线、`HF_HUB_OFFLINE=1`）：样例中文语音正确转写并生成 txt/srt/json；证明包内模型可用。
- `bin\audio-probe.cmd`：成功输出声学 JSON；`bin\asr-check.cmd`：VAD 对照正常，判定「转写可信」。
- `bin\vw.cmd probe` / `grid`：用样例视频正常产出 `timeline.json` 与 3×3 图版。
- `bin\fetch-bili.cmd`：匿名拉取一段 580 秒公开视频，产出 852×480 H.264 + AAC mp4（约 68 MB）；随后 `bin\vw.cmd probe` 对全片 17,398 帧量测成功（实际耗时约 19 秒）。验证用的临时文件已删除，不在包内。

---

## 第三方许可

- video-watch-plus / vw.py：MIT，见 `skills\video-watch-plus\vendor\LICENSE.video-watch` 与 `skills\video-watch-plus\LICENSE`；
- FFmpeg：GPL 构建，见包内 `tools\video-watch\ffmpeg-master-latest-win64-gpl\LICENSE.txt`；
- ImageMagick：见 `tools\video-watch\ImageMagick\LICENSE.txt`；
- faster-whisper small 权重：Systran，MIT（模型卡）。
