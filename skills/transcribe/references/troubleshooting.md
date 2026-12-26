# transcribe 排障

这里只记录**实际踩过**的坑，按症状查。

## 重建环境

venv 丢失、或 import 报错时，用 DSH 自带的 Python 重建（不要用系统 `python`，那是应用商店占位符）：

```powershell
$py = 'D:\dsh-home\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
& $py -m venv D:\tools\video-watch\venv
$vp = 'D:\tools\video-watch\venv\Scripts\python.exe'
& $vp -m pip install "faster-whisper==1.2.1" "av<19" "numpy"
& $vp -c "import faster_whisper, av; print(faster_whisper.__version__, av.__version__)"
```

预期输出 `1.2.1 18.1.1`。

## 症状 → 原因

| 症状 | 原因 | 处理 |
|---|---|---|
| `TypeError: open() got an unexpected keyword argument 'metadata_errors'` | av ≥ 19 移除了该参数，faster-whisper 1.2.1 仍在用 | 必须 `av<19`；已钉 18.1.1 |
| 下载模型卡住、401、`Xet` 相关错误 | 国内直连 HF 超时；huggingface_hub 默认走 Xet 传输 | `HF_ENDPOINT=https://hf-mirror.com`、`HF_HUB_DISABLE_XET=1`（`.cmd` 里已设） |
| 终端中文全是乱码 | 控制台代码页不是 UTF-8 | `.cmd` 已设 `PYTHONIOENCODING=utf-8`；PowerShell 读文件时用 `Get-Content -Encoding UTF8` |
| `.srt` 在播放器里乱码 | 无 BOM 被当成 GBK | 脚本按 `utf-8-sig` 写，勿改成 `utf-8` |
| `.cmd` 一执行就报 `'...' 不是内部或外部命令`、句子被腰斩 | 批处理里混了 UTF-8 中文 + `chcp 65001`，cmd.exe 按 OEM 代码页解析导致行错位 | `.cmd` 保持**纯 ASCII**；中文只放 `.py` |
| `从该文件提取音轨失败` | 视频没有音频流，或音轨编码异常 | 先 `ffprobe -show_entries stream=codec_type` 确认；无音轨就是没有可识别内容 |
| 转写出一段通顺但明显没说过的话 | 无人声音轨上的幻觉 | 先跑 `audio_probe.py` 判型，再用 `asr_hallucination_check.py` 证伪 |
| 转完发现源文件不见了 | 默认"转完即焚"：源文件被移入回收站 | 从回收站还原；下次加 `--keep-source` 或 `--keep` |
| 回收站里找不到刚删的文件 | U 盘/网络盘没有回收站服务，或删在别的卷 | 这类位置用 `--keep-source`；重要文件先备份 |

## 已做的取舍

- 音轨统一转成 16 kHz 单声道 PCM WAV 再喂模型：mp3/m4a/aac/opus/flac 与视频容器走同一条路，也绕开 PyAV 版本差异。
- 模型每次运行重新加载（约 2–4 秒）；批量转多个文件时这点开销可忽略，单文件短音频才明显。
- 输出写在媒体同目录（`--out` 可改），不集中到临时目录。
- 默认"转完即焚"：文稿删除、源媒体进回收站。删除只发生在转写成功之后，失败路径不动文件。
