#!/usr/bin/env bash
# cinetic_grade.sh — a QUICK cinematic look via ffmpeg: letterbox + cine grade + grain + vignette.
#
# This is a preview/first-pass look so a rough cut already feels cinematic — NOT a final grade.
# The real grade belongs in DaVinci Resolve (resolve-editor) with a proper LUT/node tree.
# Values come from cinetic.json (the signature preset).
#
# Usage:
#   cinetic_grade.sh INPUT [--out FILE] [--aspect 2.39|2.35|1.85|none]
#                    [--grain 0.04] [--vignette 0.12] [--contrast 1.08] [--sat 0.92]
#                    [--lut FILE.cube] [--dry-run]
#
#   --aspect   letterbox ratio (adds black bars, keeps full frame). none = no bars.  (2.39)
#   --lut      apply a .cube LUT instead of the faked eq/curves grade.
#   --dry-run  print the ffmpeg command, run nothing.
set -euo pipefail

IN=""; OUT=""; ASPECT="2.39"; GRAIN="0.04"; VIG="0.12"; CON="1.08"; SAT="0.92"; LUT=""; DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --out)      OUT="${2:?}"; shift 2 ;;
    --aspect)   ASPECT="${2:?}"; shift 2 ;;
    --grain)    GRAIN="${2:?}"; shift 2 ;;
    --vignette) VIG="${2:?}"; shift 2 ;;
    --contrast) CON="${2:?}"; shift 2 ;;
    --sat)      SAT="${2:?}"; shift 2 ;;
    --lut)      LUT="${2:?}"; shift 2 ;;
    --dry-run)  DRY=1; shift ;;
    -h|--help)  sed -n '2,20p' "$0"; exit 0 ;;
    -*) echo "Unknown option: $1" >&2; exit 2 ;;
    *)  IN="$1"; shift ;;
  esac
done
[ -n "$IN" ] || { echo "error: no input. See --help." >&2; exit 2; }
[ "$DRY" -eq 1 ] || [ -f "$IN" ] || { echo "error: no such file: $IN" >&2; exit 2; }
stem="$(basename "${IN%.*}")"; OUT="${OUT:-${stem}.cinetic.mp4}"

# build the filtergraph
fg=""
# 1) grade: LUT if given, else a restrained cine grade (contrast + slight desat + warm/cool split)
if [ -n "$LUT" ]; then
  fg="lut3d=file='${LUT}'"
else
  # eq for contrast/saturation; curves nudges shadows cool, highlights warm (teal-orange, gentle)
  fg="eq=contrast=${CON}:saturation=${SAT}:brightness=0.01"
  fg="${fg},curves=r='0/0.02 0.5/0.5 1/0.98':b='0/0.06 0.5/0.5 1/0.92'"
fi
# 2) film grain
fg="${fg},noise=alls=$(awk -v g="$GRAIN" 'BEGIN{printf "%d", g*250}'):allf=t+u"
# 3) vignette
fg="${fg},vignette=PI*${VIG}"
# 4) letterbox: matte black bars top+bottom to the target ratio (keeps the full frame & size).
#    Assumes a widescreen target (>= source ratio), which every event preset is (2.39/2.35/1.85).
if [ "$ASPECT" != "none" ]; then
  r="$(awk -v a="$ASPECT" 'BEGIN{print a+0}')"
  bh="(ih-iw/${r})/2"   # bar height, evaluated per-frame from real dims
  fg="${fg},drawbox=x=0:y=0:w=iw:h=${bh}:color=black:t=fill"
  fg="${fg},drawbox=x=0:y=ih-${bh}:w=iw:h=${bh}:color=black:t=fill"
fi

FF=(ffmpeg -y -i "$IN" -vf "$fg" -c:v libx264 -crf 18 -preset medium -c:a copy "$OUT")
echo "look: aspect=${ASPECT} grade=$([ -n "$LUT" ] && echo "LUT:$LUT" || echo "eq+curves") grain=${GRAIN} vignette=${VIG}"
if [ "$DRY" -eq 1 ]; then printf '%q ' "${FF[@]}"; echo; echo "(dry run)"; exit 0; fi
command -v ffmpeg >/dev/null || { echo "error: ffmpeg not found. brew install ffmpeg" >&2; exit 3; }
"${FF[@]}"
echo "✓ wrote $OUT"
