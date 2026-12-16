---
name: capcut-handoff
description: Build a FULL CapCut event edit for you to finish by hand — the primary skill for CapCut videographers (weddings, birthdays, cinematic, reels). Claude authors a JSON edit spec → a CapCut draft with beat-synced cuts, per-clip trim + slow-mo, transitions, intro animations, Ken Burns, a music track with fades, opening/closing billboards, lower-thirds, and SRT captions. You open the draft in CapCut and do the creative finishing. For deep DaVinci Resolve control use resolve-editor; for UI/motion titles use av-editor. Ships tested capcut_build.py + capcut_draft.py.
---

# capcut-handoff — full CapCut event-edit builder

CapCut is where you finish by hand. This skill gets you **80% of the way there before you open it**:
Claude writes a JSON edit spec, and `capcut_build.py` turns it into a real CapCut draft — beat-synced
cuts, titles, music, captions, the works — that opens in CapCut for you to do the creative pass. The
creative cut, grade and feel stay yours.

> **Unofficial & version-fragile:** `pycapcut` writes CapCut's draft schema, which changes between
> CapCut versions. If a draft won't open, update `pycapcut` (or CapCut) and rebuild. The effect names
> are version-specific too — run `--list` to get the valid ones for your CapCut. The builder skips an
> unknown effect name gracefully, so a spec never crashes on a renamed effect.

## Setup
```bash
pip install pycapcut
python capcut_build.py --list        # the transition/intro/outro/filter names valid for YOUR CapCut
```
CapCut draft folder (macOS, typical): `~/Movies/CapCut/User Data/Projects/com.lveditor.draft`

## Two tools
- **`capcut_build.py edit.json`** — the **full** builder (spec-driven). The main tool.
- **`capcut_draft.py --clips … --obb … --cbb …`** — a **quick** lay-down (clips + billboards) via flags, no spec.

## The edit spec (`edit.example.json` ships as a template)
```bash
python capcut_build.py edit.json          # → draft_content.json  (or set "draft_folder" to save into CapCut)
```
| Field | Meaning |
|---|---|
| `name`, `size` (`reel`=1080×1920 / `landscape`=1920×1080), `fps` | project basics |
| `draft_folder` | CapCut projects dir → the draft appears in CapCut directly; `null` → writes `draft_content.json` |
| `music` `{path,in,volume,fade_in,fade_out}` | music bed, capped to the song length, with fades |
| `beat_cut` `{beats_csv,every}` | **cut-to-music**: clip durations snap to the beat grid (see below) |
| `clips[]` `{path,in,dur,speed,transition,intro,filter,filter_intensity,kenburns}` | the sequence; `speed<1`=slow-mo, `kenburns`=slow push-in on stills |
| `obb` / `cbb` `{text,sub,intro,outro}` | opening / closing billboards, names + date, with text animations |
| `lower_thirds[]` `{text,at,dur}` | names/roles over the footage |
| `captions_srt` | a Whisper SRT → imported as a styled caption track |

Each element lands on its own track (base video, music, titles, titles-sub, lower-thirds, captions)
so nothing overlaps and you can rearrange freely in CapCut.

## The full event workflow
1. **Ingest / organise** the footage and the song.
2. **Beat-sync** — `python beat_markers.py song.mp3 --fps 30 --out beats.csv` (from `resolve-editor`), then set `beat_cut` in the spec so cuts land on the beat. (Tested.)
3. **Captions** — Whisper → SRT (`av-production` `captions.sh`) → `captions_srt`.
4. **Titles** — OBB (couple's names + date), CBB (thank-you / @handle), lower-thirds (names/roles), each with a text intro.
5. **Music** — path + volume + fades.
6. **Build** — `capcut_build.py edit.json` (add `"draft_folder"` to drop it straight into CapCut).
7. **Finish in CapCut** — your creative cut, colour, effects, timing → export.

## Slow-mo · Ken Burns · filters
`"speed": 0.5` on a clip = slow-mo; `"kenburns": true` = a slow push-in on a still; `"filter": "<name>"`
applies a CapCut LUT/look (names from `--list`). Transitions and clip intros likewise use `--list` names.

## Honest division of labour
- **Claude:** assembles the draft — beat-cut structure, trims, titles, music, captions, slow-mo/Ken Burns scaffolding.
- **You:** the creative cut, pacing, colour grade, effect taste, final timing. CapCut does what it does best in your hands.

## capcut-handoff vs resolve-editor vs av-editor
- **capcut-handoff** — you finish in CapCut (fast, mobile/social); Claude builds the full draft. *Your main route.*
- **resolve-editor** — Claude drives DaVinci Resolve live (deeper control, cinematic colour) if you ever move up to Resolve.
- **av-editor** — Remotion UI/motion-graphics + the parameterised OBB/CBB title generator (render a title clip to import).

## Checklist
- [ ] `--list` run once to confirm effect names for your CapCut version
- [ ] Song → `beats.csv`; `beat_cut` set so cuts snap to the beat
- [ ] Clips trimmed (`in`/`dur`), slow-mo / Ken Burns where it serves the moment
- [ ] OBB + CBB (names + date) and lower-thirds, with text intros
- [ ] Captions SRT imported if needed; music with fades
- [ ] Draft opens in *your* CapCut version (rebuild if the schema drifted)
- [ ] You do the creative cut + grade + effects by hand

## Notes
**Tested in the workspace:** beat-sync, and the full build — clips with trim/speed/slow-mo, beat-cut,
music + fades, clip intros, Ken Burns keyframes, OBB/CBB + subs with text animations, lower-thirds,
SRT captions, reel and landscape. `pycapcut` is unofficial; keep it roughly in step with CapCut.
Pairs with `resolve-editor`, `av-editor` (titles), and `av-production` (captions/transcode toolchain).
