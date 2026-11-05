#!/usr/bin/env bash
# produce.sh — one-command seamless video flow for the TWP AV pipeline.
#   cut silence (optional) -> clean+normalize audio (+duck music) -> captions
#   -> re-aspect for the platform -> final H.264 encode.
#
# Usage:
#   ./produce.sh input.mp4                         # -> input.final.mp4 (16:9, soft SRT)
#   ./produce.sh talk.mp4 --target reel --burn     # 9:16, captions burned in
#   ./produce.sh demo.mp4 --music bed.mp3 --cut     # duck music under voice, auto-cut silence
#
# Flags:
#   --target yt|reel|square   output aspect (yt=1920x1080, reel=1080x1920, square=1080x1080). default yt
#   --music FILE              background track, auto-ducked under the voice
#   --cut                     remove silence first (needs auto-editor: pip install auto-editor)
#   --burn                    hardcode captions (for social). default = soft .srt beside the output
#   --no-captions             skip Whisper captions entirely
#   MODEL=small               caption model size (env; passed to captions.sh)
#
# Needs: ffmpeg. Optional: auto-editor (--cut), a Whisper engine (captions; see captions.sh).
set -euo pipefail

IN="${1:?usage: produce.sh input.mp4 [--target yt|reel|square] [--music f] [--cut] [--burn] [--no-captions]}"; shift
TARGET=yt; MUSIC=""; DOCUT=0; BURN=0; CAPS=1
while [ $# -gt 0 ]; do case "$1" in
  --target) TARGET="$2"; shift 2;;
  --music)  MUSIC="$2";  shift 2;;
  --cut)    DOCUT=1; shift;;
  --burn)   BURN=1; shift;;
  --no-captions) CAPS=0; shift;;
  *) echo "unknown flag: $1"; exit 1;;
esac; done

command -v ffmpeg >/dev/null || { echo "ffmpeg required."; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"
STEM="${IN%.*}"; OUT="${STEM}.final.mp4"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

case "$TARGET" in
  yt)     W=1920; H=1080;;
  reel)   W=1080; H=1920;;
  square) W=1080; H=1080;;
  *) echo "bad --target (yt|reel|square)"; exit 1;;
esac

# 1) optional silence cut
CUT="$TMP/cut.mp4"
if [ "$DOCUT" = 1 ] && command -v auto-editor >/dev/null; then
  echo "1/5  cutting silence (auto-editor)…"
  auto-editor "$IN" --no-open -o "$CUT" >/dev/null
else
  [ "$DOCUT" = 1 ] && echo "1/5  --cut requested but auto-editor not installed (pip install auto-editor) — skipping"
  cp "$IN" "$CUT"
fi

# 2) clean + normalize audio (+ optional music duck), remux onto the cut video
echo "2/5  cleaning + normalizing audio…"
ffmpeg -y -i "$CUT" -af "afftdn=nf=-25,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 "$TMP/voice.wav" >/dev/null 2>&1
if [ -n "$MUSIC" ]; then
  echo "     ducking music under voice…"
  ffmpeg -y -i "$MUSIC" -i "$TMP/voice.wav" -filter_complex \
    "[0:a]volume=0.5[m];[m][1:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[md];[md][1:a]amix=inputs=2:duration=shortest:normalize=0[a]" \
    -map "[a]" "$TMP/audio.wav" >/dev/null 2>&1
else
  cp "$TMP/voice.wav" "$TMP/audio.wav"
fi
AV="$TMP/av.mp4"
ffmpeg -y -i "$CUT" -i "$TMP/audio.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest "$AV" >/dev/null 2>&1

# 3) captions (timed to the cut video) via the sibling captions.sh
SRT=""
if [ "$CAPS" = 1 ] && [ -x "$HERE/captions.sh" ]; then
  echo "3/5  generating captions (Whisper)…"
  if "$HERE/captions.sh" "$AV" >/dev/null 2>&1; then SRT="${AV%.*}.srt"; echo "     -> captions ready (PROOFREAD for names/jargon)"; else
    echo "     caption engine not found — skipping (install whisper.cpp or faster-whisper)"; fi
else
  [ "$CAPS" = 1 ] && echo "3/5  captions.sh not executable — skipping captions"
fi

# 4) build the video filter: re-aspect (scale+pad) then optional burn-in
echo "4/5  re-aspecting to $TARGET (${W}x${H})…"
VF="scale=${W}:${H}:force_original_aspect_ratio=decrease,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1"
if [ "$BURN" = 1 ] && [ -n "$SRT" ]; then
  VF="${VF},subtitles=${SRT}:force_style='FontName=Inter,FontSize=18,PrimaryColour=&HFFFFFF&,OutlineColour=&H80000000&,BorderStyle=3,MarginV=70'"
fi

# 5) final encode
echo "5/5  encoding -> $OUT"
ffmpeg -y -i "$AV" -vf "$VF" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k "$OUT" >/dev/null 2>&1

echo "done: $OUT"
if [ -n "$SRT" ] && [ "$BURN" = 0 ]; then cp "$SRT" "${STEM}.final.srt"; echo "soft captions: ${STEM}.final.srt (ship alongside for YouTube/seminar)"; fi
