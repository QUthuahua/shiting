#!/usr/bin/env python3
r"""Download one public Bilibili video page for local watching (anonymous API).

Uses only the packaged ``bilibili_api`` library and ffmpeg. No cookies, no account
credentials and no existing bili-cli state are loaded. Anonymous access is limited
to the quality Bilibili offers without login (currently up to 480p for typical
videos). Streams are muxed with ffmpeg stream-copy (no re-encoding).

Usage:
    fetch-bili.cmd BV1xx411c7mD
    fetch-bili.cmd "https://www.bilibili.com/video/BV1xx411c7mD" -o D:\clips\demo.mp4
    fetch-bili.cmd BV1xx411c7mD --page 2 -o second-page.mp4
"""
from __future__ import annotations

import argparse
import asyncio
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

BV_RE = re.compile(r"BV[0-9A-Za-z]{10}")


def _urls(track: dict) -> list[str]:
    urls = [track.get("baseUrl") or track.get("base_url")]
    urls += list(track.get("backupUrl") or track.get("backup_url") or [])
    # Stable upos hosts first; mcdn peer-CDN hosts often refuse connections.
    return sorted({u for u in urls if u}, key=lambda u: "mcdn" in u)


def _pick_video(tracks: list[dict]) -> dict:
    pool = [s for s in tracks if _urls(s)]
    if not pool:
        raise RuntimeError("没有可用的视频流。")
    # Prefer H.264 for broad player/ffmpeg compatibility, then height and bitrate.
    avc = [s for s in pool if "avc1" in str(s.get("codecs", "")).lower()]
    pool = avc or pool
    return max(pool, key=lambda s: (s.get("height") or 0, s.get("bandwidth") or 0))


def _pick_audio(tracks: list[dict]) -> dict:
    pool = [s for s in tracks if _urls(s)]
    if not pool:
        raise RuntimeError("没有可用的音频流。")
    return max(pool, key=lambda s: s.get("bandwidth") or 0)


def _run_ffmpeg(ffmpeg: str, headers: str, video_urls: list[str], audio_urls: list[str], out: Path) -> None:
    last_err = ""
    for vurl in video_urls[:3]:
        for aurl in audio_urls[:3]:
            if out.exists():
                out.unlink()
            cmd = [
                ffmpeg, "-nostdin", "-y", "-loglevel", "error",
                "-headers", headers, "-i", vurl,
                "-headers", headers, "-i", aurl,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c", "copy", "-movflags", "+faststart", str(out),
            ]
            proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True)
            if proc.returncode == 0 and out.exists() and out.stat().st_size > 1000:
                return
            last_err = proc.stderr.decode("utf-8", errors="ignore")[-1200:]
            if out.exists():
                try:
                    out.unlink()
                except OSError:
                    pass
    raise RuntimeError("ffmpeg 下载/封装失败：\n" + last_err)


async def _download(bvid: str, page: int, output: str | None) -> int:
    from bilibili_api import video

    v = video.Video(bvid=bvid)  # anonymous: deliberately no credential
    info = await v.get_info()
    pages = info.get("pages") or []
    if page < 1 or page > len(pages):
        raise RuntimeError(f"分 P 超出范围：视频共 {len(pages)} 个分 P。")
    pg = pages[page - 1]
    title = info.get("title") or bvid
    duration = pg.get("duration") or info.get("duration") or 0
    print(f"标题  {title}")
    print(f"分P   {page}/{len(pages)}  cid={pg.get('cid')}  时长 {duration}s")
    print("获取流地址（匿名、最高可用画质）…")
    data = await v.get_download_url(cid=pg["cid"])
    dash = data.get("dash") or {}
    vtrack = _pick_video(dash.get("video") or [])
    atrack = _pick_audio(dash.get("audio") or [])
    print(
        f"视频流 {vtrack.get('width')}x{vtrack.get('height')} "
        f"{vtrack.get('codecs')}  {int(vtrack.get('bandwidth') or 0) // 1000} kbps"
    )
    print(
        f"音频流 {atrack.get('codecs')}  "
        f"{int(atrack.get('bandwidth') or 0) // 1000} kbps"
    )

    ffmpeg = os.environ.get("VW_FFMPEG") or shutil.which("ffmpeg")
    if not ffmpeg or not os.path.exists(ffmpeg):
        raise RuntimeError("找不到 ffmpeg（设置 VW_FFMPEG 或通过 bin\\fetch-bili.cmd 运行）。")

    out = Path(output or f"{bvid}.mp4").expanduser().resolve()
    if out.exists():
        raise RuntimeError(f"输出文件已存在，未覆盖：{out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part" + out.suffix)
    ua = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    )
    headers = f"User-Agent: {ua}\r\nReferer: https://www.bilibili.com/\r\n"
    print("下载并用 ffmpeg 无损封装为 mp4（直连 CDN，可能需要一点时间）…")
    try:
        await asyncio.to_thread(
            _run_ffmpeg, ffmpeg, headers, _urls(vtrack), _urls(atrack), tmp
        )
        if tmp.stat().st_size <= 1000:
            raise RuntimeError("下载结果为空。")
        tmp.replace(out)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass
    print(f"完成  {out}  ({out.stat().st_size / 1024 / 1024:.1f} MB)")
    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description="匿名下载一个公开 B 站视频到本地 mp4（供 video-watch-plus 全片分析）。")
    ap.add_argument("video", help="BV 号或 B 站视频链接")
    ap.add_argument("--page", type=int, default=1, help="分 P 序号，默认 1")
    ap.add_argument("-o", "--output", default=None, help="输出 mp4 路径，默认当前目录 <BV>.mp4")
    args = ap.parse_args()
    m = BV_RE.search(args.video)
    if not m:
        ap.error("没能从输入里找到 BV 号")
    bvid = m.group(0)
    try:
        code = asyncio.run(_download(bvid, args.page, args.output))
    except Exception as exc:
        print(f"失败：{type(exc).__name__}: {exc}", file=sys.stderr)
        code = 1
    raise SystemExit(code)


if __name__ == "__main__":
    main()
