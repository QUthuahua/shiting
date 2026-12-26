#!/usr/bin/env python3
r"""transcribe.py —— 给视频/音频文件出带时间轴的转写。

用法
    transcribe.cmd "D:\some\clip.mp4"                 # 中文，small 模型
    transcribe.cmd "talk.m4a" --model medium --lang auto
    transcribe.cmd "meeting.mp4" --srt --keep         # 保留文件（不删任何东西）

默认（转完即焚）：文字打印到终端后，删掉这次生成的 .txt/.srt/.json，
**并删掉源媒体文件**（走回收站，可恢复）。转写失败或无语音时一律不删。
要留任何东西就加 --keep。

设计取舍
    - 这是"日常转写"入口：一遍 VAD 转写，快、结果直接可用。
    - 需要判断"到底有没有人声/是不是幻觉"时，改用技能的
      scripts/asr_hallucination_check.py（VAD 对照 + 强制出字 + 重复模板句检测）。
    - 音频统一交给 ffmpeg 解码成 16k 单声道 WAV，再喂模型：
      这样 mp3/m4a/aac/opus/flac 和视频容器走同一条路，也避开 PyAV 版本差异。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

PACKAGE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PACKAGE_CONFIG = os.path.join(PACKAGE_ROOT, "config", "vw.config.json")
PACKAGE_FFMPEG = os.path.join(
    os.path.dirname(__file__),
    "ffmpeg-master-latest-win64-gpl",
    "bin",
    "ffmpeg.exe" if os.name == "nt" else "ffmpeg",
)
PACKAGE_HF_HOME = os.path.join(PACKAGE_ROOT, "models", "huggingface")
if not os.environ.get("HF_HOME") and os.path.isdir(PACKAGE_HF_HOME):
    os.environ["HF_HOME"] = PACKAGE_HF_HOME
    os.environ.setdefault("HF_HUB_OFFLINE", "1")

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".config", "video-watch", "vw.config.json")


def find_ffmpeg(explicit: str | None = None) -> str:
    candidates = [explicit, os.environ.get("VW_FFMPEG"), PACKAGE_FFMPEG]
    for cfg_path in (os.environ.get("VW_CONFIG"), PACKAGE_CONFIG, CONFIG_PATH):
        if not cfg_path:
            continue
        try:
            with open(cfg_path, encoding="utf-8") as fh:
                candidates.append(json.load(fh).get("ffmpeg"))
        except Exception:
            pass
    candidates.append(shutil.which("ffmpeg"))
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    sys.exit("找不到 ffmpeg：用 --ffmpeg、VW_FFMPEG、vw.config.json 或 PATH 指定")


def find_ffprobe(ffmpeg: str) -> str | None:
    cand = os.path.join(os.path.dirname(ffmpeg), "ffprobe.exe" if os.name == "nt" else "ffprobe")
    return cand if os.path.isfile(cand) else shutil.which("ffprobe")


def probe_streams(ffprobe: str | None, media: str) -> dict:
    if not ffprobe:
        return {}
    p = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries",
         "stream=index,codec_type,codec_name,channels,sample_rate:format=duration",
         "-of", "json", media],
        capture_output=True, text=True, errors="replace")
    if p.returncode != 0:
        return {}
    try:
        return json.loads(p.stdout or "{}")
    except json.JSONDecodeError:
        return {}


def to_wav(ffmpeg: str, media: str, wav: str) -> None:
    p = subprocess.run(
        [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", media,
         "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav],
        capture_output=True, text=True, errors="replace")
    if p.returncode != 0 or not os.path.isfile(wav) or os.path.getsize(wav) < 1024:
        sys.exit(f"从该文件提取音轨失败（可能没有音频流）：\n{(p.stderr or '').strip()[-600:]}")


def _recycle(paths: list[str]) -> tuple[list[str], list[str]]:
    """放进回收站（可恢复）。返回 (成功, 失败)。

    用 SHFileOperationW 而不是 os.remove：源文件往往是唯一副本，
    "转完就删"一旦删错就永久没了，回收站至少留一步撤销。
    """
    if os.name != "nt":
        ok, bad = [], []
        for p in paths:
            try:
                os.remove(p)
                ok.append(p)
            except OSError:
                bad.append(p)
        return ok, bad

    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [
            ("hwnd", wintypes.HWND),
            ("wFunc", wintypes.UINT),
            ("pFrom", wintypes.LPCWSTR),
            ("pTo", wintypes.LPCWSTR),
            ("fFlags", ctypes.c_ushort),
            ("fAnyOperationsAborted", wintypes.BOOL),
            ("hNameMappings", wintypes.LPVOID),
            ("lpszProgressTitle", wintypes.LPCWSTR),
        ]

    FO_DELETE = 3
    FOF_SILENT = 0x0004
    FOF_NOCONFIRMATION = 0x0010
    FOF_ALLOWUNDO = 0x0040
    FOF_NOERRORUI = 0x0400

    src = "\0".join(os.path.abspath(p) for p in paths) + "\0\0"
    op = SHFILEOPSTRUCTW(None, FO_DELETE, src, None,
                         FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI,
                         False, None, None)
    rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    if rc == 0 and not op.fAnyOperationsAborted:
        return list(paths), []
    ok = [p for p in paths if not os.path.exists(p)]
    bad = [p for p in paths if os.path.exists(p)]
    return ok, bad


def ts(seconds: float, sep: str = ".") -> str:
    if seconds < 0:
        seconds = 0.0
    h = int(seconds // 3600)
    m = int(seconds % 3600 // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", sep)


def write_srt(segments: list[dict], path: str) -> None:
    # utf-8-sig：带 BOM。中文 Windows 上的播放器/记事本靠 BOM 判定 UTF-8，
    # 不带 BOM 的 .srt 常被当成 GBK 显示成乱码。
    with open(path, "w", encoding="utf-8-sig", newline="\n") as fh:
        for i, seg in enumerate(segments, 1):
            fh.write(f"{i}\n{ts(seg['start'], ',')} --> {ts(seg['end'], ',')}\n{seg['text']}\n\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="视频/音频 → 带时间轴的转写")
    ap.add_argument("media", help="视频或音频文件路径")
    ap.add_argument("--model", default="small",
                    help="faster-whisper 模型：tiny/base/small/medium/large-v3（默认 small）")
    ap.add_argument("--lang", default="zh", help="语言代码；auto 表示自动检测（默认 zh）")
    ap.add_argument("--srt", action="store_true", help="同时输出 .srt 字幕")
    ap.add_argument("--json", action="store_true", help="同时输出 .json")
    ap.add_argument("--keep", action="store_true",
                    help="什么都不删：保留生成的 .txt/.srt/.json 与源媒体")
    ap.add_argument("--keep-source", action="store_true",
                    help="保留源媒体，生成的文稿文件仍删")
    ap.add_argument("--no-recycle", action="store_true",
                    help="源媒体永久删除（不进回收站，不可恢复）")
    ap.add_argument("--out", default=None, help="输出文件基名（默认与媒体同目录同名）")
    ap.add_argument("--ffmpeg", default=None)
    ap.add_argument("--threads", type=int, default=0, help="推理线程数，0=自动")
    args = ap.parse_args()

    if not os.path.isfile(args.media):
        sys.exit(f"找不到文件 {args.media}")

    mediab = os.path.abspath(args.media)
    base = args.out or os.path.splitext(mediab)[0]

    ff = find_ffmpeg(args.ffmpeg)
    fp = find_ffprobe(ff)
    info = probe_streams(fp, mediab)
    streams = info.get("streams", [])
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    video = [s for s in streams if s.get("codec_type") == "video"]
    duration = float(info.get("format", {}).get("duration") or 0)

    print(f"文件   {os.path.basename(mediab)}")
    if video:
        print(f"视频流 {len(video)} 条（{video[0].get('codec_name')}）→ 只取音轨")
    if not audio:
        sys.exit("这个文件没有音频流，没有可识别的内容。")
    print(f"音频流 {audio[0].get('codec_name')}  {audio[0].get('sample_rate')}Hz  "
          f"{audio[0].get('channels')}ch  约 {duration:.1f}s")

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit('需要 faster-whisper：pip install faster-whisper "av<19"')

    print(f"模型   {args.model}（首次使用会下载权重）…")
    model = WhisperModel(args.model, device="cpu", compute_type="int8",
                         cpu_threads=args.threads or 0)
    language = None if args.lang in ("", "auto") else args.lang

    with tempfile.TemporaryDirectory(prefix="asr-") as tmp:
        wav = os.path.join(tmp, "audio.wav")
        to_wav(ff, mediab, wav)
        segments, meta = model.transcribe(
            wav, language=language, beam_size=5, vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500})

        rows = []
        for s in segments:
            text = s.text.strip()
            if text:
                rows.append({"start": round(s.start, 3), "end": round(s.end, 3),
                             "no_speech_prob": round(float(s.no_speech_prob), 3),
                             "text": text})

    if not rows:
        print("\n没识别到语音（整段静音，或音轨上没有人说话）。")
        return

    for r in rows:
        print(f"[{ts(r['start'])} → {ts(r['end'])}] {r['text']}")

    written: list[str] = []

    txt_path = base + ".txt"
    with open(txt_path, "w", encoding="utf-8-sig", newline="\n") as fh:
        fh.write("\n".join(r["text"] for r in rows) + "\n")
    written.append(txt_path)
    print(f"\n文本   {txt_path}")

    if args.srt:
        srt_path = base + ".srt"
        write_srt(rows, srt_path)
        written.append(srt_path)
        print(f"字幕   {srt_path}")

    if args.json:
        json_path = base + ".json"
        with open(json_path, "w", encoding="utf-8") as fh:
            json.dump({"media": os.path.basename(mediab), "model": args.model,
                       "language": meta.language, "duration": duration,
                       "segments": rows}, fh, ensure_ascii=False, indent=1)
        written.append(json_path)
        print(f"结构   {json_path}")

    low = [r for r in rows if r["no_speech_prob"] > 0.5]
    if len(low) == len(rows) and len(rows) >= 3:
        print("\n注意：所有分段的 no_speech 概率都偏高，可能不是人声——"
              "建议用技能的 scripts/asr_hallucination_check.py 复核。")

    # 只有转写成功（rows 非空）才走到这里；失败路径在前面已经 return，什么都不会删。
    if args.keep:
        print(f"\n已保留生成的 {len(written)} 个文件与源媒体（--keep）")
    else:
        removed, failed = [], []
        for path in written:
            try:
                os.remove(path)
                removed.append(os.path.basename(path))
            except OSError as exc:
                failed.append(f"{os.path.basename(path)}: {exc}")
        if removed:
            print(f"\n已自动删除 {len(removed)} 个生成文件：{', '.join(removed)}")
        for item in failed:
            print(f"[!] 生成文件删除失败 {item}")

        if args.keep_source:
            print("源媒体已保留（--keep-source）")
        else:
            try:
                nbytes = os.path.getsize(mediab)
                size_txt = (f"{nbytes / 1048576:.1f} MB" if nbytes >= 1048576
                            else f"{nbytes / 1024:.0f} KB")
            except OSError:
                size_txt = "大小未知"
            if args.no_recycle:
                try:
                    os.remove(mediab)
                    print(f"已永久删除源文件：{mediab}（{size_txt}，不可恢复）")
                except OSError as exc:
                    print(f"[!] 源文件删除失败，仍保留：{mediab} — {exc}")
            else:
                ok, bad = _recycle([mediab])
                if ok:
                    print(f"已把源文件移入回收站：{mediab}（{size_txt}，可从回收站还原）")
                for p in bad:
                    print(f"[!] 源文件删除失败，仍保留：{p}")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
