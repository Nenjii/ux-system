#!/usr/bin/env bash
# captions.sh — transcribe audio/video to SRT captions for event edits.
#
# Three lanes:
#   • English, fast        → Parakeet (parakeet-mlx) — NVIDIA Parakeet TDT on Apple-Silicon
#                            MLX. Very fast, top English accuracy, word timestamps. English ONLY.
#   • multilingual / mixed → Whisper (faster-whisper, else openai-whisper) — Tagalog, Ilocano,
#                            Taglish code-switching. The safe default for ceremonies.
#   • word-pop / speakers  → WhisperX — forced-alignment WORD timestamps (karaoke/word-highlight
#                            captions) and speaker DIARIZATION (label officiant vs couple vs host).
#                            Multilingual transcription; word-alignment is best in English and
#                            other well-supported languages (Tagalog alignment may be missing →
#                            it still transcribes, alignment just degrades). Diarization needs a
#                            Hugging Face token (pyannote).
#
# All three emit a .srt you feed straight into CapCut (import_srt), DaVinci Resolve, or Remotion.
#
# Usage:
#   captions.sh INPUT [--lang en|tl|ceb|auto] [--engine auto|parakeet|whisper|whisperx]
#               [--words] [--diarize] [--hf-token TOK] [--model NAME] [--out FILE.srt] [--dry-run]
#
#   --lang     en → Parakeet lane (unless --engine/--words/--diarize say otherwise).
#              auto/tl/ceb/<other> → Whisper lane; "auto" lets the engine detect.  (default: auto)
#   --engine   auto → choose by the flags below.  parakeet|whisper|whisperx → force a lane.
#   --words    word-level / karaoke captions (highlights the current word). Forces WhisperX.
#   --diarize  label speakers. Forces WhisperX; needs a HF token.
#   --hf-token pyannote/HF token for diarization (or set $WHISPERX_HF_TOKEN).
#   --model    override the model for the chosen lane.
#   --out      output .srt path.                              (default: INPUT basename + .srt)
#   --dry-run  print the resolved plan and the commands, run nothing.
#
# Install (once):
#   English lane:   pip install parakeet-mlx        # Apple Silicon
#   Multilingual:   pip install faster-whisper      # or: pip install -U openai-whisper
#   Word/diarize:   pip install whisperx            # forced alignment + pyannote diarization
#   ffmpeg is required for every lane (brew install ffmpeg).
set -euo pipefail

INPUT=""; LANG_SEL="auto"; ENGINE="auto"; MODEL=""; OUT=""; DRY=0
WORDS=0; DIARIZE=0; HF_TOKEN="${WHISPERX_HF_TOKEN:-}"
while [ $# -gt 0 ]; do
  case "$1" in
    --lang)     LANG_SEL="${2:?}"; shift 2 ;;
    --engine)   ENGINE="${2:?}"; shift 2 ;;
    --model)    MODEL="${2:?}"; shift 2 ;;
    --out)      OUT="${2:?}"; shift 2 ;;
    --words)    WORDS=1; shift ;;
    --diarize)  DIARIZE=1; shift ;;
    --hf-token) HF_TOKEN="${2:?}"; shift 2 ;;
    --dry-run)  DRY=1; shift ;;
    -h|--help)  sed -n '2,45p' "$0"; exit 0 ;;
    -*) echo "Unknown option: $1" >&2; exit 2 ;;
    *)  INPUT="$1"; shift ;;
  esac
done
[ -n "$INPUT" ] || { echo "error: no input file. See --help." >&2; exit 2; }
[ "$DRY" -eq 1 ] || [ -f "$INPUT" ] || { echo "error: no such file: $INPUT" >&2; exit 2; }

# ---- resolve the lane ----
# Word-level and diarization are WhisperX-only features; they win over engine/lang.
if [ "$WORDS" -eq 1 ] || [ "$DIARIZE" -eq 1 ]; then
  if [ "$ENGINE" != "auto" ] && [ "$ENGINE" != "whisperx" ]; then
    echo "warn: --words/--diarize need WhisperX; overriding --engine '$ENGINE'." >&2
  fi
  ENGINE="whisperx"
elif [ "$ENGINE" = "auto" ]; then
  if [ "$LANG_SEL" = "en" ]; then ENGINE="parakeet"; else ENGINE="whisper"; fi
fi
if [ "$ENGINE" = "parakeet" ] && [ "$LANG_SEL" != "en" ]; then
  echo "warn: Parakeet is English-only but --lang is '$LANG_SEL'. Switching to Whisper." >&2
  echo "      (pass --lang en to run Parakeet anyway — it will transcribe as English.)" >&2
  ENGINE="whisper"
fi

base="$(basename "$INPUT")"; stem="${base%.*}"
OUT="${OUT:-${stem}.srt}"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
wav="$work/${stem}.16k.wav"

have() { command -v "$1" >/dev/null 2>&1; }
py_has() { python3 -c "import importlib,sys; sys.exit(0 if importlib.util.find_spec('$1') else 1)" 2>/dev/null; }

FF_CMD=(ffmpeg -y -i "$INPUT" -ac 1 -ar 16000 -vn "$wav")

run_parakeet() {
  local m="${MODEL:-mlx-community/parakeet-tdt-0.6b-v2}"
  local PK_CMD=(parakeet-mlx "$wav" --model "$m" --output-format srt --output-dir "$work")
  if [ "$DRY" -eq 1 ]; then printf '  %q ' "${PK_CMD[@]}"; echo; return 0; fi
  have parakeet-mlx || { echo "error: parakeet-mlx not found. pip install parakeet-mlx" >&2; exit 3; }
  "${PK_CMD[@]}"
  mv -f "$work/${stem}.16k.srt" "$OUT"
}

run_whisperx() {
  local m="${MODEL:-large-v3}"
  local lang_arg="$LANG_SEL"; [ "$lang_arg" = "auto" ] && lang_arg=""
  local WX_CMD=(whisperx "$wav" --model "$m" --output_format srt --output_dir "$work" --task transcribe)
  [ -n "$lang_arg" ] && WX_CMD+=(--language "$lang_arg")
  [ "$WORDS" -eq 1 ] && WX_CMD+=(--highlight_words True)
  if [ "$DIARIZE" -eq 1 ]; then
    WX_CMD+=(--diarize)
    if [ -n "$HF_TOKEN" ]; then WX_CMD+=(--hf_token "$HF_TOKEN")
    else echo "warn: --diarize without a HF token; set --hf-token or \$WHISPERX_HF_TOKEN (pyannote needs it)." >&2; fi
  fi
  if [ "$DRY" -eq 1 ]; then printf '  %q ' "${WX_CMD[@]}"; echo; return 0; fi
  have whisperx || { echo "error: whisperx not found. pip install whisperx" >&2; exit 3; }
  "${WX_CMD[@]}"
  mv -f "$work/${stem}.16k.srt" "$OUT"
}

run_whisper() {
  local lang_arg="$LANG_SEL"; [ "$lang_arg" = "auto" ] && lang_arg=""
  if py_has faster_whisper || { [ "$DRY" -eq 1 ] && ! have whisper; }; then
    local m="${MODEL:-large-v3}"
    if [ "$DRY" -eq 1 ]; then
      echo "  faster-whisper (python) model=$m lang=${lang_arg:-auto} → $OUT"; return 0
    fi
    FW_MODEL="$m" FW_WAV="$wav" FW_LANG="$lang_arg" FW_OUT="$OUT" python3 - <<'PY'
import os
from faster_whisper import WhisperModel
def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=int(t%60); ms=int((t-int(t))*1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
model=WhisperModel(os.environ["FW_MODEL"], device="auto", compute_type="int8")
lang=os.environ["FW_LANG"] or None
segs,_=model.transcribe(os.environ["FW_WAV"], language=lang, vad_filter=True, word_timestamps=False)
with open(os.environ["FW_OUT"],"w",encoding="utf-8") as f:
    for i,s in enumerate(segs,1):
        f.write(f"{i}\n{ts(s.start)} --> {ts(s.end)}\n{s.text.strip()}\n\n")
PY
  else
    local m="${MODEL:-large-v3}"
    local WH_CMD=(whisper "$wav" --model "$m" --output_format srt --output_dir "$work" --task transcribe)
    [ -n "$lang_arg" ] && WH_CMD+=(--language "$lang_arg")
    if [ "$DRY" -eq 1 ]; then printf '  %q ' "${WH_CMD[@]}"; echo; return 0; fi
    have whisper || { echo "error: no whisper found. pip install faster-whisper (or openai-whisper)" >&2; exit 3; }
    "${WH_CMD[@]}"
    mv -f "$work/${stem}.16k.srt" "$OUT"
  fi
}

run_engine() {
  case "$ENGINE" in
    parakeet) run_parakeet ;;
    whisperx) run_whisperx ;;
    whisper)  run_whisper ;;
    *) echo "error: unknown engine '$ENGINE'" >&2; exit 2 ;;
  esac
}

echo "plan: engine=$ENGINE  lang=$LANG_SEL  words=$WORDS  diarize=$DIARIZE  in=$INPUT  out=$OUT"
if [ "$DRY" -eq 1 ]; then
  echo "would run:"; printf '  %q ' "${FF_CMD[@]}"; echo
  run_engine
  echo "(dry run — nothing executed)"; exit 0
fi

have ffmpeg || { echo "error: ffmpeg not found. brew install ffmpeg" >&2; exit 3; }
"${FF_CMD[@]}" </dev/null >/dev/null 2>&1
run_engine
echo "✓ wrote $OUT  ($(grep -c '^[0-9]\+$' "$OUT" 2>/dev/null || echo '?') cues)"
