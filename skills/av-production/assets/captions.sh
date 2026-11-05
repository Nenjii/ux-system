#!/usr/bin/env bash
# captions.sh — video/audio -> SRT captions, with optional burn-in.
# Auto-detects a Whisper engine: whisper.cpp (Mac/Apple Silicon, fastest there)
# else faster-whisper (pip, CPU/NVIDIA). Proofread the SRT afterward — Whisper
# misses names, jargon, and acronyms.
#
# Usage:
#   ./captions.sh input.mp4                 # -> input.srt
#   ./captions.sh input.mp4 --burn          # -> input.srt + input.captioned.mp4
#   MODEL=small ./captions.sh input.mp4     # model size (tiny/base/small/medium/large-v3)
#
# One-time setup (pick your platform):
#   Mac:     brew install whisper-cpp ffmpeg   (model: whisper-cpp downloads on first run, or get ggml-*.bin)
#   NVIDIA:  pip install faster-whisper ; (ffmpeg via your package manager)
#   Any:     pip install faster-whisper        (CPU fallback works everywhere)
set -euo pipefail

IN="${1:?usage: captions.sh input.(mp4|mov|wav|mp3) [--burn]}"
BURN="${2:-}"
MODEL="${MODEL:-small}"            # small is a good speed/quality default for talks
STEM="${IN%.*}"
SRT="${STEM}.srt"
WAV="${STEM}.__audio.wav"

command -v ffmpeg >/dev/null || { echo "ffmpeg not found — install it first."; exit 1; }

echo "1/3  extracting 16kHz mono audio…"
ffmpeg -y -i "$IN" -ar 16000 -ac 1 -c:a pcm_s16le "$WAV" >/dev/null 2>&1

echo "2/3  transcribing ($MODEL)…"
if command -v whisper-cli >/dev/null || command -v whisper-cpp >/dev/null || command -v main >/dev/null; then
  BIN="$(command -v whisper-cli || command -v whisper-cpp || command -v main)"
  # whisper.cpp writes <out>.srt ; model path via WHISPER_MODEL or default ggml file
  "$BIN" -m "${WHISPER_MODEL:-models/ggml-${MODEL}.bin}" -f "$WAV" -osrt -of "$STEM" >/dev/null
elif python3 -c "import faster_whisper" 2>/dev/null; then
  python3 -I - "$WAV" "$SRT" "$MODEL" <<'PY'
import sys
from faster_whisper import WhisperModel
wav, srt, model = sys.argv[1], sys.argv[2], sys.argv[3]
m = WhisperModel(model, device="auto", compute_type="auto")
segs, _ = m.transcribe(wav, vad_filter=True)
def ts(t):
    h=int(t//3600); mm=int((t%3600)//60); s=t%60
    return f"{h:02d}:{mm:02d}:{s:06.3f}".replace('.',',')
with open(srt,"w",encoding="utf-8") as f:
    for i,seg in enumerate(segs,1):
        f.write(f"{i}\n{ts(seg.start)} --> {ts(seg.end)}\n{seg.text.strip()}\n\n")
print("wrote", srt)
PY
else
  echo "No Whisper engine found. Install one:"
  echo "  Mac:    brew install whisper-cpp   (then set WHISPER_MODEL=path/to/ggml-$MODEL.bin)"
  echo "  Any:    pip install faster-whisper"
  rm -f "$WAV"; exit 1
fi

rm -f "$WAV"
echo "    -> $SRT   (proofread it: names, jargon, acronyms)"

if [ "$BURN" = "--burn" ]; then
  OUT="${STEM}.captioned.mp4"
  echo "3/3  burning captions in -> $OUT"
  ffmpeg -y -i "$IN" -vf "subtitles=${SRT}:force_style='FontName=Inter,FontSize=18,PrimaryColour=&HFFFFFF&,OutlineColour=&H80000000&,BorderStyle=3,MarginV=60'" -c:a copy "$OUT" >/dev/null 2>&1
  echo "    -> $OUT"
else
  echo "3/3  skip burn-in (pass --burn to hardcode captions for social)"
fi
