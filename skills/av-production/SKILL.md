---
name: av-production
description: The audio + video production toolchain behind reels, demos, seminars, and pitch videos — sourcing (yt-dlp), screen/mic capture (Playwright, OBS), scene rendering (Remotion, Hyperframes), editing/encoding (ffmpeg), audio cleanup/loudness/voiceover, and captions/subtitles (Whisper → SRT/VTT, burn-in). Use when editing or producing any video or audio, generating captions/transcripts, recording a seminar or demo, cleaning up audio, or downloading source footage. The toolchain ux-showcase and ux-motion-reel call into; for an editable, layered project you keep editing in a localhost editor, use av-editor. Ships a captions.sh helper.
---

# AV production — the video + audio toolchain

The tools and the pipeline behind any video: a product reel (`ux-showcase`), a pattern explainer
(`ux-motion-reel`), a recorded seminar, or a pitch video. This skill is the *how* (the toolchain);
`ux-showcase` is the *what/why* (structure). All of it is free/open and runs locally.

## The pipeline
**Story → Source → Capture → Render scenes → Edit/encode → Audio → Captions → Output.**
Plan the **story first** — the beats (the Showcase Arc) in `ux-showcase/assets/storyboard.md` — then
capture to match. A good edit can't save a video with no narrative; the beats come before the tools.

## Seamless one-command flow (ships `assets/produce.sh`)
Rather than hand-running each step, `produce.sh` chains the back half of the pipeline into one
command: optional **silence-cut** → **clean + normalize audio** (+ duck music) → **captions** →
**re-aspect for the platform** → **final encode**. It calls `captions.sh` for the Whisper step.
```bash
./produce.sh talk.mp4                        # 16:9, soft .srt beside the file
./produce.sh talk.mp4 --target reel --burn   # 9:16, captions burned in for social
./produce.sh demo.mp4 --music bed.mp3 --cut  # duck music, auto-cut dead air first
```
Needs ffmpeg; `--cut` needs **auto-editor** (`pip install auto-editor`); captions need a Whisper
engine. One raw recording in → one finished, captioned, correctly-sized video out.

**Tools for editing workflows (pick by how much control you want):**
- **auto-editor** — auto-cuts silence/dead air from talks and demos (the biggest time-saver). Used by `--cut`.
- **ffmpeg** (via `produce.sh`) — the scripted, repeatable pipeline. Default.
- **editly / Revideo / Remotion** — *programmatic*, templated edits in JSON/code when you reuse a format across videos.
- **Shotcut / Kdenlive** — free GUI editors (MLT engine) for hand-editing; `melt` scripts the same engine.
Default to `produce.sh` for a seminar/demo/reel; reach for a GUI only when a cut needs human judgment.

## Locked decisions (the algorithm)
| Stage | Tool (default) | Notes |
|---|---|---|
| Source footage | **yt-dlp** | only content you own or are licensed to use — see Rights below |
| Screen capture (the app demo) | **Playwright** scripted, or **OBS** for freeform/webcam | record at the target aspect; Playwright gives repeatable, clean takes |
| Render HTML/React scenes | **Hyperframes** (quick) / **Remotion** (templated; mind its license) | from `ux-showcase` |
| Edit · trim · concat · encode · GIF | **ffmpeg** | cheatsheet in `ux-showcase/assets/ffmpeg-cheatsheet.md` |
| Audio cleanup / loudness / ducking | **ffmpeg** filters (afftdn/arnndn, loudnorm, sidechaincompress) | commands below |
| Voiceover (TTS) | **Piper** (local, free) or a cloud TTS | natural local voices; or record your own |
| Captions / subtitles / transcript | **Whisper** → SRT/VTT, ffmpeg burn-in | `whisper.cpp` on Mac, `faster-whisper` on NVIDIA, `WhisperX` for word-level |
| Final encode | **ffmpeg** H.264 CRF ~20, yuv420p, AAC | platform specs below |

## Source — yt-dlp (with rights)
`yt-dlp URL` downloads video; `-x --audio-format mp3` for audio only; `-f "bv*+ba/b"` best quality;
`--download-sections "*00:30-00:45"` a clip. **Rights first:** only download content you own, that
is licensed (CC/stock), or that you have permission to use. Downloading copyrighted video to reuse
in a client deliverable violates most ToS and copyright — use licensed stock (Pexels, Pixabay,
your own footage) for anything you ship. This matters doubly for client work.

## Audio — ffmpeg filters
```bash
# Denoise (gentle): afftdn ; stronger: arnndn with an RNNoise model
ffmpeg -i in.wav -af afftdn=nf=-25 clean.wav
# Normalize loudness: -14 LUFS for web/social, -16 for podcast (two-pass is tighter)
ffmpeg -i in.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 norm.wav
# Duck music under voice (sidechain): voice keys the compressor on the music
ffmpeg -i music.mp3 -i voice.wav -filter_complex \
  "[0:a][1:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[m];[m][1:a]amix=inputs=2:duration=longest" mixed.wav
```

## Captions — Whisper (ships `assets/captions.sh`)
Captions are not optional: ~85% of social video is watched muted, and they're an accessibility
requirement for seminars. **First decide the source:**
- **Spoken-word** (talks, demos with narration, seminars) → **Whisper**, below.
- **Type/music-driven film** (on-screen text, no voiceover) → **build the SRT from the script**, not
  Whisper — there's no speech to transcribe, and script-sourced cues are exact and preserve names,
  acronyms, and bilingual lines (e.g. Tagalog + English) that Whisper mangles. Time the cues to the
  script's section timecodes.

For spoken-word, pick the engine:
- **whisper.cpp** — Mac/Apple Silicon default (Metal, ~10× realtime, no Python). Your MacBook Air's best option.
- **faster-whisper** — fastest on an NVIDIA GPU; Python; segment-level captions.
- **WhisperX** — adds **word-level timestamps** (sub-100ms) and speaker labels — use for tight/karaoke captions or multi-speaker seminars.
Produce an **SRT** (editable) or **VTT** (web `<track>`), then either keep it as a soft subtitle or
burn it in for social. `assets/captions.sh` does audio-extract → transcribe → SRT, with an optional ffmpeg burn-in. Always proofread the SRT — Whisper misses names, jargon, and acronyms (DICT, PCPR, RADIUS…).
```bash
# burn an SRT into a video (styled, readable, safe-area):
ffmpeg -i in.mp4 -vf "subtitles=captions.srt:force_style='FontName=Inter,FontSize=18,PrimaryColour=&HFFFFFF&,OutlineColour=&H80000000&,BorderStyle=3,MarginV=60'" -c:a copy out.mp4
```

## Output specs (platform table)
| Target | Aspect / size | Encode |
|---|---|---|
| YouTube / pitch screen | 16:9 1920×1080 | H.264 CRF 18–20, yuv420p, AAC 160–192k, −14 LUFS |
| Reel / TikTok / Shorts | 9:16 1080×1920 | same; captions burned in; text in the safe area (avoid bottom ~20%) |
| LinkedIn / X | 16:9 or 1:1 | same; assume muted → captions essential |
| Seminar recording | 16:9 1080p (or source) | screen + webcam (OBS); soft SRT + a proofread transcript |

## Checklist
- [ ] Seamless path: `produce.sh` used for the back half (cut→audio→captions→aspect→encode), or each step run deliberately
- [ ] Source footage is owned/licensed (yt-dlp used only within rights)
- [ ] Captured at the target aspect; clean repeatable take (Playwright) or OBS for cam
- [ ] Audio denoised + normalized to −14 LUFS; music ducked under voice
- [ ] Captions generated (right Whisper engine), **proofread** for names/jargon, SRT/VTT delivered
- [ ] Captions burned in for social (readable, in the safe area); soft SRT for YouTube/seminar
- [ ] Final encode H.264 CRF ~20, yuv420p, AAC; correct aspect per platform
- [ ] On-signature look carried from `ux-showcase` / `ux-motion-reel`
