---
name: transcribe
description: 把视频或音频文件转成带时间轴的文字和字幕（本地 faster-whisper，CPU 推理，音频不出机器）。当用户要求转写/听写/提取台词/出 SRT、给出 mp3/m4a/wav/aac/flac 或 mp4/mkv/mov/录屏/会议录音的路径、问"这段音频说了什么"，或需要判断一条音轨里到底有没有人声时使用。
whenToUse: 用户提供音频或视频文件要求转写、要字幕、要提取语音内容；或怀疑某条音轨是纯音乐、当前转写像幻觉。
---

# transcribe — 视频/音频转文字

本机已装好，直接调用，**不要重新 pip install**。

## 一条命令

```powershell
cmd /c "D:\tools\video-watch\transcribe.cmd" "D:\path\to\file.mp4" --srt
```

在 agent 的 shell 里必须经 `cmd.exe /c` 调用（`.cmd` 不是 PowerShell 原生可执行）。
不要用 `python`：PATH 上的 `python` 是 Windows 应用商店的占位符，会直接失败。

## 参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `--model` | `small` | `tiny`/`base`/`small`/`medium`/`large-v3`；越大越准越慢 |
| `--lang` | `zh` | 语言代码；`auto` 自动检测（中英混说用 `auto`，纯中文用 `zh` 更稳） |
| `--srt` | 关 | 额外输出 `.srt` 字幕 |
| `--json` | 关 | 额外输出 `.json`（分段 + no_speech 概率） |
| `--keep` | 关 | 什么都不删：文稿与源媒体都保留 |
| `--keep-source` | 关 | 只保留源媒体，生成的文稿仍删 |
| `--no-recycle` | 关 | 源文件永久删除，不进回收站（不可恢复） |
| `--out` | 与媒体同名 | 输出基名 |
| `--threads` | 自动 | 推理线程数 |

## 输出与清理（转完即焚）

终端打印 `[00:00:04.000 → 00:00:09.100] 文本`。转写**成功**后依次清理：

1. 生成的 `<base>.txt`（`.srt`/`.json` 按开关）直接删除；
2. **源媒体文件移入回收站**（可还原），不是永久删除。

失败路径一律不动原文件：没有音频流、整段静音、模型报错，都是先退出，
文件留着。

要留下东西：

| 想要 | 加什么 |
|---|---|
| 全都不删（文稿 + 源文件） | `--keep` |
| 只留源媒体 | `--keep-source` |
| 源文件永久删、不进回收站 | `--no-recycle` |

文稿编码 UTF-8 **带 BOM**（中文 Windows 的记事本/播放器靠 BOM 判编码）。
视频只取音轨（`-vn`），画面不参与。

> **这条链会删原文件。** 默认把源文件送进回收站；U 盘、网络盘这类没有回收站的位置
> 可能直接永久删除。源文件只此一份时用 `--keep-source`。

## 速度

CPU、`small`、int8：实测 **0.64× 实时**（60 秒音频 38 秒出结果，含模型加载）。1 小时录音约 35–40 分钟。
长音频先用 `base` 出草稿、关键段落再换 `small`/`medium` 复核，比全程上大模型划算。

## 先判"有没有人声"，再决定信不信转写

Whisper 在**无人声**音轨（纯 BGM、环境音）上不会返回空，会生成听起来很正常的模板句。
只要怀疑，先跑声学侦察（纯物理量，不依赖语言模型）：

```powershell
& "D:\tools\video-watch\venv\Scripts\python.exe" `
  "D:\dsh-home\skills\video-watch-plus\scripts\audio_probe.py" "文件.mp4" --json out\probe.json
```

判为"器乐/音乐为主，未见人声特征"时，转写结果按幻觉处理。

需要正式证伪（VAD 对照 + 强制出字 + 重复模板句检测）：

```powershell
$env:HF_ENDPOINT='https://hf-mirror.com'; $env:HF_HUB_DISABLE_XET='1'
& "D:\tools\video-watch\venv\Scripts\python.exe" `
  "D:\dsh-home\skills\video-watch-plus\scripts\asr_hallucination_check.py" "文件.mp4" --model small --lang zh
```

判据：**互不重叠的时间窗输出完全相同文本 → 幻觉**，无论多通顺。

## 已知边界

- `small` 对专业术语、人名、口音、多人抢话会错字；数字与专名最不稳。
- 分段边界由 VAD 决定，不是逐字对齐；字幕要精确卡点得人工微调。
- 音频不出机器，但首次用某模型会从 hf-mirror 下载权重（`small` ≈ 464 MB）。
- 听不了实时麦克风；那是 Voice Input bundle 的事，与这条链无关。

## 环境

| 项 | 值 |
|---|---|
| 入口 | `D:\tools\video-watch\transcribe.cmd` / `transcribe.py` |
| Python | `D:\tools\video-watch\venv\Scripts\python.exe`（faster-whisper 1.2.1、av 18.1.1） |
| ffmpeg | `D:\tools\video-watch\ffmpeg-master-latest-win64-gpl\bin`（`vw.config.json` 已指向它） |
| 模型缓存 | `%USERPROFILE%\.cache\huggingface\hub` |

装坏或 venv 丢失时，按 `references/troubleshooting.md` 重建；不要改 profile，也不要装到 DSH 自带运行时里。
