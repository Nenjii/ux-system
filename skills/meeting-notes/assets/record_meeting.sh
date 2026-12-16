#!/usr/bin/env bash
# record_meeting.sh — capture a Meet/Zoom/Teams meeting's AUDIO (system + your mic) on macOS,
# so you can transcribe it yourself instead of relying on the platform's live captions.
#
# WHY a virtual device: macOS won't let an app record system output directly. You route the
# meeting's sound through a virtual cable (BlackHole, free) and record THAT together with your mic.
#
# ONE-TIME SETUP (macOS):
#   1. brew install blackhole-2ch        (or download from existing.github.io/BlackHole)
#   2. Audio MIDI Setup → create an **Aggregate Device** = [BlackHole 2ch] + [your Mic].
#        → record this; it carries both the incoming meeting audio and your voice.
#   3. Audio MIDI Setup → create a **Multi-Output Device** = [BlackHole 2ch] + [your Speakers/Headphones],
#        and set it as the system output (or the meeting app's speaker) so the far side's audio reaches
#        BlackHole AND you still hear it.
#   (Windows: use VB-CABLE + a "Stereo Mix"/WASAPI loopback and record with ffmpeg -f dshow.)
#
# CONSENT: tell participants you're recording for notes and get their OK before you start —
# especially for work/legal calls. This records real people's voices.
#
# Usage:
#   record_meeting.sh --list                                 # show capture devices, then exit
#   record_meeting.sh --device "Aggregate Device" --out mtg.wav
#   record_meeting.sh --device 2 --chunk 300 --out mtg.wav    # 5-min chunks for near-live notes
#   record_meeting.sh --device "Aggregate Device" --dry-run
#
#   --device  avfoundation audio device name or index (default: "Aggregate Device")
#   --out     output file; .wav (16k mono, transcription-ready) or .m4a.   (default: meeting.wav)
#   --chunk   split into N-second segments (chunk_000.wav, …) so you can transcribe as they land.
#   --dry-run print the ffmpeg command, run nothing.
#
# Stop with Ctrl-C (or `q`). Then: captions.sh <out> --diarize   → transcript with speakers.
set -euo pipefail

DEVICE="Aggregate Device"; OUT="meeting.wav"; CHUNK=""; DRY=0; LIST=0
while [ $# -gt 0 ]; do
  case "$1" in
    --device)  DEVICE="${2:?}"; shift 2 ;;
    --out)     OUT="${2:?}"; shift 2 ;;
    --chunk)   CHUNK="${2:?}"; shift 2 ;;
    --list)    LIST=1; shift ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) sed -n '2,40p' "$0"; exit 0 ;;
    -*) echo "Unknown option: $1" >&2; exit 2 ;;
    *)  echo "Unexpected arg: $1" >&2; exit 2 ;;
  esac
done

have() { command -v "$1" >/dev/null 2>&1; }

if [ "$LIST" -eq 1 ]; then
  echo "Capture devices (look under 'AVFoundation audio devices'):"
  if [ "$DRY" -eq 1 ]; then echo "  ffmpeg -f avfoundation -list_devices true -i \"\""; exit 0; fi
  have ffmpeg || { echo "error: ffmpeg not found. brew install ffmpeg" >&2; exit 3; }
  ffmpeg -hide_banner -f avfoundation -list_devices true -i "" 2>&1 | sed -n '/audio devices/,$p' || true
  exit 0
fi

# 16k mono wav is transcription-ready; other extensions keep ffmpeg defaults + re-encode.
ext="${OUT##*.}"
enc=(-ac 1 -ar 16000)
[ "$ext" = "m4a" ] && enc=(-c:a aac -b:a 128k)

FF=(ffmpeg -hide_banner -f avfoundation -i ":${DEVICE}" "${enc[@]}")
if [ -n "$CHUNK" ]; then
  stem="${OUT%.*}"
  FF+=(-f segment -segment_time "$CHUNK" -reset_timestamps 1 "${stem}_%03d.${ext}")
  target="${stem}_000.${ext} …"
else
  FF+=("$OUT")
  target="$OUT"
fi

echo "recording device='${DEVICE}' → ${target}${CHUNK:+  (chunks of ${CHUNK}s)}"
echo "(make sure participants consented. Ctrl-C or q to stop.)"
if [ "$DRY" -eq 1 ]; then printf '%q ' "${FF[@]}"; echo; echo "(dry run)"; exit 0; fi
have ffmpeg || { echo "error: ffmpeg not found. brew install ffmpeg" >&2; exit 3; }
"${FF[@]}"
echo "✓ done → ${target}. Next: captions.sh ${OUT%.*}*.${ext} --diarize"
