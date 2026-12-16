---
name: cinetic
description: The signature cinematic event look — a cine + kinetic recipe so weddings, birthdays, and cinematic cuts read the same whichever tool finishes them (DaVinci Resolve, CapCut, or Remotion). Locks the look (2.39 letterbox, restrained teal-orange grade, grain, 24fps feel), the motion (cuts on downbeats, speed ramps on energy peaks, slow-mo on emotional beats), the audio (music-led, duck under vows), and the titles (OBB/CBB). Ships cinetic.json (the preset) + cinetic_grade.sh (an ffmpeg quick-look). Pairs with resolve-editor, capcut-handoff, av-editor, music_energy.py, ux-craft.
---

# cinetic — the signature cinematic event look

Not a new editor — a **recipe** the editors apply so every cinematic deliverable looks like *yours*,
whether you finish in Resolve, CapCut, or Remotion. The decisions are made once here; the tool-specific
skills just carry them out. Preset lives in `assets/cinetic.json`.

## When it fires
A wedding/birthday/engagement film, a "cinematic" reel, a highlight cut — anything where the brief is
*mood*, not information. For fast social finishing without the full look, go straight to `capcut-handoff`.

## The look (locked — in cinetic.json)
- **2.39:1 letterbox**, **24fps feel**, 180° shutter (natural motion blur — don't over-sharpen).
- **Restrained teal-orange grade**: contrast ~1.08, saturation ~0.92, warm skin / cool shadows. Pushed
  gently, never Instagram-filter. Real grade in Resolve with a LUT; `cinetic_grade.sh` fakes it for a preview.
- **Film grain ~0.04** + **subtle vignette ~0.12** so it doesn't read as sterile digital.

## The motion (the "kinetic" half)
- **Cut on downbeats** (`beat_markers.py`) — the grid your cuts snap to.
- **Speed-ramp on energy peaks** (`music_energy.py` → `ramps[]`): 100% → 40–50% → 100% into/out of each hit.
- **Slow-mo the emotional beats** (first kiss, candle blow, the glance) to 40–50%.
- **Let shots breathe** — not every beat is a cut. Hold the ones that matter.

## The audio & titles
- **Music leads.** Duck dialogue to ~-12 dB; duck hard (~-18) under vows/speeches so the words carry.
- **OBB**: names + date, minimal serif, slow fade + gentle push-in (~1.2s). **CBB**: date / handle / "shot by", quiet.

## Apply it, per tool
- **Resolve (`resolve-editor`)** — real grade (LUT/nodes), ingest, `beat_markers.py` + `music_energy.py`
  markers for cuts/ramps, OBB/CBB, render. The accurate path.
- **CapCut (`capcut-handoff`)** — fold the preset into `edit.json`: `reel/landscape` + letterbox, `beat_cut`
  from beats, speed/slow-mo on peak clips, OBB/CBB. Fast mobile finishing.
- **Remotion (`av-editor`)** — letterbox + grade as a wrapper, ramps as `interpolate` speed, kinetic titles.
- **Quick look (any)** — `cinetic_grade.sh clip.mp4` stamps the letterbox+grade+grain onto a rough cut so it
  already feels cinematic before the real grade. `--lut look.cube` to preview a real LUT; `--dry-run` to inspect.

## cinetic_grade.sh (preview grade — ffmpeg)
```bash
pip/brew install ffmpeg
cinetic_grade.sh ceremony.mp4 --out ceremony.cinetic.mp4        # 2.39 + grade + grain + vignette
cinetic_grade.sh ceremony.mp4 --lut teal_orange.cube           # preview a real LUT instead
cinetic_grade.sh ceremony.mp4 --aspect 1.85 --grain 0.02       # tune the look
```
Output keeps the full 1920×1080 canvas with matte bars (the image isn't cropped away). **Tested**:
letterbox math + grade render verified. This is a first-pass look, **not** the final grade — grade for real in Resolve.

## Honest limits
- `cinetic_grade.sh` is a preview: ffmpeg `eq`/`curves` ≠ a Resolve node tree. Use a `.cube` LUT for anything delivered.
- Speed-ramp points from `music_energy.py` are **hints** (±~1 beat on ambiguous material) — nudge them to the real impact.
- The look is tuned for a widescreen matte (2.39/2.35/1.85) over ≤16:9 footage.

## Checklist
- [ ] Letterbox + grade + grain applied (preview via cinetic_grade.sh, final grade in Resolve)
- [ ] Cuts on downbeats; ramps/slow-mo on the energy peaks and the emotional beats
- [ ] Music leads; dialogue/vows ducked
- [ ] OBB/CBB in the signature style
- [ ] Verified on the real footage — the look is restrained, not over-graded

## Notes
Preset: `assets/cinetic.json`. Quick-look: `assets/cinetic_grade.sh`. Pairs with `resolve-editor`,
`capcut-handoff`, `av-editor`, `music_energy.py` (resolve-editor), and `ux-craft` (name the motion principles).
