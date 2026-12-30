# 视听 (Shiting) — A Local Video-Watching & Listening Toolkit for AI Agents

**English** | [中文](README.md)

> **Drop in a video link. Let it do the watching and listening.**
> No need to hunt for subtitles first, and no need to drag the progress bar to the very end yourself.

## In one sentence

A Windows-local audio/video analysis toolkit: give it **an accessible public video URL or a local file**. It uses `ffmpeg` to inspect the whole video and sample frames, uses `faster-whisper` to transcribe the entire audio track locally, then aligns **visuals, speech, and timestamps** into a verifiable viewing record — so an AI Agent does more than read the title or captions; it can actually go through the video.

**Packaged**: 2026-12-26 ｜ **Platform**: Windows 10/11 x64 ｜ **Location**: example layout at `D:\视听` (the wrapper scripts under `bin\` derive the package root from their own location).

---

## Practical use cases (start here)

> **Someone sends you a 30-minute video and you only want the gist? Hand the link to an Agent and let it do both the watching and the listening for you.**

- 🎓 **Courses, lectures, and tutorials that are too long to watch end to end**: measure the full video first, then extract keyframes for illustration. Get a **timestamped chapter outline + key points + snapshots of important slides/board notes + a sentence-by-sentence transcript**; jump straight to the second you want to revisit.
- 🎬 **Creator research, finding hooks, brainstorming topics**: break a video into **opening hook → turning point → climax → ending**, with timestamps and exact quotes for each segment. Evidence you can actually check for competitor research, remix scripts, and topic idea banks.
- 🔍 **Content moderation / fact-checking / forensics**: subtitles say one thing while the screen shows another? **Cross-check three evidence streams: sampled frames, speech transcription, and acoustic measurements.** Every finding maps back to "the picture at this second" or "this line", instead of being a model's guess.
- 🎮 **Game guides / software tutorials / hardware reviews**: tiny on-screen recipes, version numbers, UI prompts, and spec tables are **cropped and enlarged for reading**. Turn long workflows into "what to do first, what comes next, where the materials are, and what usually goes wrong".
- 🏢 **Internal training / meeting recordings / interviews**: local faster-whisper **offline transcription — audio never leaves the machine and is not uploaded to any third party**. Even sensitive recordings and internal material can be turned into timecoded transcripts with peace of mind.
- 🗂️ **Build a citable index for your videos**: output TXT / SRT / JSON plus keyframe sheets. Paste them into your notes or a RAG knowledge base, and jump straight to the original quote and picture when searching — no more scrubbing through the video again.
- 🤖 **Plug into Agent automation workflows**: call `.cmd` commands in one line; fetching → full-video measurement → frame sampling → transcription and verification can be chained together. Great for batch topic research, competitor tracking, content digests, and operations reviews.

**Scope in one sentence**: as long as you have **an accessible public video link** or **a local audio/video file**, the same pipeline applies. It suits talking-head videos, courses, screen recordings, gameplay, software demos, reviews, and short clips.

**The platform is not the limit — getting the original footage is**: the package ships a one-click anonymous stream fetcher for public Bilibili videos. For other sites, an Agent can use a general downloader (e.g. `yt-dlp`) or inspect a public share page to obtain the complete audio and video, then pass it to the same local toolchain. Public Douyin share links have worked in testing. YouTube requires network access plus `yt-dlp` (not yet tested here because this machine could not reach YouTube).

**Automation on Windows**: the `.cmd` wrappers can be invoked directly by an Agent's shell. No GUI, and no need for you to sit there dragging the progress bar.

**Not suitable / not possible today**

- ⚠️ **No link is guaranteed to work 100% of the time**: login walls, private, paid, DRM-protected, live, anti-scraping-hardened, or region-locked videos may not be retrievable. Plain `b23.tv` short links also need to be resolved to a BV ID first. The built-in anonymous Bilibili fetcher tops out at about 480p; higher quality requires a logged-in session or an external downloader.
- ❌ **Not a real-time tool**: no live-stream support, no real-time microphone transcription, no live captioning.
- ❌ **No login, no paywalled content**: premium membership videos, paid/tipped-exclusive videos, private videos, and age-restricted videos are outside the anonymous scope.
- ❌ **Not a cloud service or an online subtitle translator**: no cloud API and no large-model inference in the loop. Transcription is local CPU inference, and long videos take a while (a 35-minute video took about 7 minutes with the small model).
- ❌ **Not an editor or generator**: it does not produce or modify videos; it only analyzes them.
- ❌ **Not frame-by-frame semantic review**: ffmpeg performs pixel/motion measurements on every frame, but what actually gets "looked at" are timestamped contact sheets and keyframes. Dense small text or ultra-fast flashes need denser sampling or a higher-resolution source.

---

## What problem it solves

Feeding captions alone only tells you **what was said**, not **what the screen actually showed**. Screenshots alone lose the speech and the passage of time. This project places both kinds of evidence on one timeline:

1. **Measure**: `ffmpeg` scans the whole video frame by frame to find cuts, freezes, motion curves, and silences — zero visual tokens spent, giving you the structure of the entire video first.
2. **Look**: produce overview sheets, keyframes, and zoomed crops from the measurement results to read screen content and interface text.
3. **Listen**: run an acoustic probe first to see whether there is human speech, then transcribe with local faster-whisper, plus VAD on/off comparisons and forced decoding to guard against hallucinations.
4. **Cross-check**: timing comes from measurement, on-screen text comes from enlarged original frames, and speech is cross-validated between acoustic measurements and ASR. Only then do conclusions get made.

## Core components

| Component | Purpose |
|---|---|
| `bin\vw.cmd` → `skills\video-watch-plus\vendor\vw.py` | Whole-video measurement (probe), sampling plan (plan), contact sheets (grid), temporal strips (seq), crop & zoom (read), report |
| `bin\audio-probe.cmd` | Acoustic probe: tells whether a track is mostly speech, music, or silence — keeps Whisper from inventing dialogue over pure BGM |
| `bin\transcribe.cmd` | Full-track local transcription; outputs timestamped TXT / SRT / JSON |
| `bin\asr-check.cmd` | Compares VAD-on and VAD-off results to detect transcription hallucinations |
| `bin\fetch-bili.cmd` | Anonymous fetch of a public Bilibili video stream as local mp4 (≈480p, remuxed without re-encoding) |
| `bin\bili.cmd` | Bilibili CLI (metadata, subtitles, top comments, etc.; state isolated inside the package, logged out by default) |
| `tools\video-watch\` | ffmpeg, ffprobe, ImageMagick, Python 3.12 venv, faster-whisper |
| `models\huggingface\` | Local speech model `faster-whisper-small` weights (about 464 MB) |

## Typical workflow

The examples below assume the package is at `D:\视听`:

```bat
:: 1) From a public Bilibili video (skip this step and use your own local file instead)
D:\视听\bin\fetch-bili.cmd BV号 -o D:\clips\demo.mp4

:: 2) See the structure of the whole video + overview sheet
D:\视听\bin\vw.cmd doctor
D:\视听\bin\vw.cmd probe D:\clips\demo.mp4 --out D:\clips\work
D:\视听\bin\vw.cmd plan D:\clips\work\timeline.json
D:\视听\bin\vw.cmd grid --media D:\clips\demo.mp4 --frames 25 --cols 5 --out D:\clips\work

:: 3) Listen: acoustic probe → full-track transcription → hallucination check
D:\视听\bin\audio-probe.cmd D:\clips\demo.mp4 --json D:\clips\work\audio_probe.json
D:\视听\bin\transcribe.cmd D:\clips\demo.mp4 --lang zh --srt --json --keep --out D:\clips\work\transcript
D:\视听\bin\asr-check.cmd D:\clips\demo.mp4 --model small --lang zh
```

> ⚠️ By default `transcribe` is "burn after reading": on success it moves the source media to the Recycle Bin and deletes intermediate transcripts. Always pass `--keep` if you want to preserve the source file (it also keeps the generated txt/srt/json alongside the source media).

More subcommands (`sheet / seq / read / report`, etc.), rules, and caveats are documented in `skills\video-watch-plus\SKILL.md`; full Bilibili CLI commands are in `skills\bili-cli\references\commands.md`.

## Repository edition vs. full offline bundle

- **The Git repository tracks only lightweight files** (scripts, configuration, and docs — 44 files in total). `.gitignore` excludes model weights, Python runtimes, virtualenvs, ffmpeg, ImageMagick, and other large binaries to stay within GitHub's limits.
- Therefore, **a fresh clone is not a ready-to-run offline bundle**: rebuild the Python environments from `requirements-video-watch.txt` / `requirements-bili-cli.txt`, and supply ffmpeg, ImageMagick, and the model yourself. The full offline bundle (~1.55 GB) is not stored in this repository; pack it locally or distribute it separately via GitHub Releases.
- The wrapper scripts derive paths from their own directory; if you rename or move the folder, keep invoking them through `bin\`.

## Privacy by design

- The repository contains no account credentials, cookies, login QR codes, audit/history records, or personal media. `state/` is excluded by `.gitignore`.
- `bin\bili.cmd` roots its state inside the package at `state\bili-cli`; it does not read or write any existing Bilibili login state in your user directory.
- `bin\fetch-bili.cmd` only calls public anonymous endpoints and carries no cookies.
- The transcription wrappers enforce `HF_HUB_OFFLINE=1` and point to the bundled model — **audio is never uploaded and no network is used**.
- ⚠️ If you log in to Bilibili inside this package, credentials will be written under `state/`. Always make sure it has not been shipped when sharing or uploading the repository.

## Known limitations

- `faster-whisper-small` is adequate for Chinese speech, but proper nouns and homophones can be wrong; cross-check against on-screen captions or a glossary. Other languages can use `--lang auto`, with accuracy varying by language.
- `transcribe` defaults to "burn after reading": after success it moves the source media to the Recycle Bin and cleans up outputs. Always pass `--keep` to keep things.
- Anonymous Bilibili fetching tops out around 480p; higher quality or membership content requires a logged-in session or an external downloader, and this project does not collect those credentials.
- Stream-fetching methods for third-party platforms are not stable APIs: site redesigns or anti-bot changes can break them at any time. The most reliable part of this project is the local measurement, frame sampling, transcription, and cross-checking after you have the audio/video in hand.
- Frame sampling is a trade-off between **coverage** and **per-frame clarity**. To read small on-screen UI text, crop and enlarge the specific timestamp or use a higher-resolution source.
- As with the upstream tools, the optional `gif` and `ocr` subcommands of `vw.py` require `Pillow` / `RapidOCR`, which are not installed in this package's venv. This does not affect `probe / plan / grid / seq / read / report` or transcription.

## Disclaimer (important)

- **Lawful use only**: this project is for lawful personal learning, research, content analysis, and technical exchange. Users must comply with the laws and regulations of their jurisdiction, the terms of service of any platform they access, robots rules, and community guidelines, and are responsible for their own actions and consequences.
- **Do not abuse**: do not use this project to infringe copyrights, privacy rights, reputation rights, or other lawful rights; do not bypass login walls, paywalls, regional restrictions, DRM, or other access controls; do not perform malicious, high-frequency, or large-scale scraping; do not download or distribute unauthorized content. The built-in anonymous Bilibili fetcher is only for publicly accessible videos and does not grant any right to use the content.
- **Rights remain with their owners**: audio/video, images, subtitles, transcripts, and other outputs downloaded, captured, transcribed, or analyzed through this project remain the property of their respective rights holders. Users must ensure they have the necessary authorization or that their use falls within a legally permitted exception, and must not pass off analysis results as original material or use them for infringement.
- **AI output can be wrong**: transcripts, acoustic classifications, frame-based readings, and summaries are generated by automated tools and may contain typos, omissions, hallucinations, or misjudgments. They are not guarantees of fact and are not legal or professional advice; go back to the original footage and evidence before citing them.
- **Third-party services are not guaranteed**: third-party endpoints, website rules, and models that fetching and transcription rely on may change, throttle, or fail at any time. This project is not affiliated with, partnered with, or endorsed by any platform or third party mentioned, and makes no guarantee about their legality, accuracy, or long-term availability.
- **Provided "as is"**: this software and its documentation are provided on an "AS IS" basis, without any express or implied warranty, including but not limited to merchantability, fitness for a particular purpose, accuracy, and non-infringement. To the maximum extent permitted by law, the authors are not liable for any direct, indirect, incidental, special, or consequential damages arising from the use of or inability to use this project.
- **Use means understanding**: by using this project, you acknowledge that you have read, understood, and accepted the above. If you do not agree, please stop using it immediately.

---

## Directory at a glance

```text
D:\视听\
├─ README.md                 Chinese README
├─ README.en.md              English README (this file)
├─ requirements-*.txt        Dependency lists for the two Python environments
├─ bin\                      Wrapper scripts (vw / audio-probe / transcribe / asr-check / fetch-bili / bili)
├─ config\vw.config.json     Empty by default; paths are injected dynamically by bin\_env.cmd
├─ fonts\consola.ttf         Font used for annotated sheets
├─ models\                   faster-whisper small weights (~464 MB)
├─ runtime\                  Base Python 3.12.14 / 3.14.8 runtimes
├─ skills\                   Scripts and docs for video-watch-plus / transcribe / bili-cli
├─ tools\video-watch\        venv, ffmpeg/ffprobe, ImageMagick, transcribe.py
├─ tools\bili-cli\venv314\   bili-agent, bilibili-api-python
└─ state\                    Created at runtime only; isolated bili-cli state (absent by default)
```

`bin\_env.cmd` sets `SIGHT_HOME`, `VW_CONFIG`, `VW_FFMPEG`, `VW_FFPROBE`, `VW_MAGICK`, `VW_FONT`, `BILI_CLI_HOME`, `HF_HOME`, `HF_HUB_OFFLINE=1`, `HF_HUB_DISABLE_XET=1`, and `PYTHONIOENCODING=utf-8` in the current process, and prepends the bundled ffmpeg, ImageMagick, and both venvs' `Scripts` folders to `PATH`.

- Both `venv\pyvenv.cfg` files point to `runtime\python312` / `runtime\python314`; invoking a bundled `venv\Scripts\python.exe` really uses the bundled runtime.
- `transcribe.py` prefers the in-package `config` / `ffmpeg` / `models`; `skills\video-watch-plus\vendor\vw.py` is upstream code with two Windows compatibility fixes (see `patches\vw-windows-fixes.patch`).
- Added by this package: `bin\fetch-bili.cmd` / `bin\fetch_bili_video.py` (anonymous fetching of public Bilibili streams; no account is read).

## Verification notes from packaging (2026-12-26)

- `bin\vw.cmd doctor`: ffmpeg / ffprobe / magick / font / numpy / faster-whisper all passed; required components ready.
- `bin\transcribe.cmd` (offline, `HF_HUB_OFFLINE=1`): the sample Chinese speech transcribed correctly and produced txt/srt/json, proving the bundled model works.
- `bin\audio-probe.cmd`: produced acoustic JSON successfully. `bin\asr-check.cmd`: VAD on/off comparison worked and judged the transcript trustworthy.
- `bin\vw.cmd probe` / `grid`: the sample video produced `timeline.json` and a 3×3 contact sheet normally.
- `bin\fetch-bili.cmd`: anonymously fetched a 580-second public video as an 852×480 H.264 + AAC mp4 (about 68 MB); `bin\vw.cmd probe` then measured all 17,398 frames successfully (about 19 seconds).
- Separately, this package was used for a complete local analysis of a 35:25 public Douyin video (62,263 frames measured, 6×6 overview sheet, 60 keyframes, and 813 local transcript segments). Fetching from Douyin was a one-off manual parsing of a public share page and is not included in the package scripts.

## Third-party licenses

- video-watch-plus / vw.py: MIT — see `skills\video-watch-plus\vendor\LICENSE.video-watch` and `skills\video-watch-plus\LICENSE`
- FFmpeg: GPL build — see `tools\video-watch\ffmpeg-master-latest-win64-gpl\LICENSE.txt` in the bundle
- ImageMagick: see `tools\video-watch\ImageMagick\LICENSE.txt` in the bundle
- faster-whisper small weights: Systran (MIT, model card)
