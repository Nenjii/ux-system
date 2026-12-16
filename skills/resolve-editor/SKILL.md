---
name: resolve-editor
description: Claude-assisted editing of real event footage — weddings, birthdays, cinematic films, reels — in DaVinci Resolve. The creative cut stays yours; Claude drives the tedious work through Resolve's scripting API: ingest/organize footage, beat-sync markers (cut-to-music), rough assembly, OBB/CBB title sequences, captions, reel reframe, and render presets. Use for real-footage event/cinematic/wedding edits and highlight reels — NOT UI/motion-graphics (that's av-editor). Ships a tested beat-marker tool + Resolve drive-scripts. Pairs with av-editor (titles), av-production (toolchain), capcut-handoff.
---

# resolve-editor — Claude as your assistant editor in DaVinci Resolve

**The creative cut is yours.** Which take of the vows, the hold on the tears, the timing of the kiss
to the music, the colour mood — that's your craft, and no tool replaces it. Claude's job is the
tedious 60% *around* your decisions: ingest, organise, beat-sync, rough assembly, titles, captions,
reframe, render.

**Why DaVinci Resolve:** free, genuinely cinematic-grade (its colour page is unmatched for wedding/
film work), and — unlike CapCut or Premiere — it has an official **Python scripting API**, so Claude
can actually *operate* it rather than poke at its UI.

## Setup (once)
Add to `~/.zshrc` (macOS), then restart the shell — Resolve must be **open** when scripts run:
```bash
export RESOLVE_SCRIPT_API="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting"
export RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
export PYTHONPATH="$PYTHONPATH:$RESOLVE_SCRIPT_API/Modules/"
pip install librosa            # beat detection (or: pip install aubio)
```
**Live-control option:** install a Resolve **MCP server** (e.g. `samuelgursky/davinci-resolve-mcp`)
so Claude drives Resolve through MCP tools in real time instead of you running scripts by hand.

## The workflow (who does what)
| Stage | Claude (scripted) | You (creative) |
|---|---|---|
| **Ingest** | `resolve_ingest.py` — import cards, bin by scene, rough lay-down | review the pulls |
| **Organise** | rename/sort, proxies, flag dupes | pick the selects |
| **Beat-sync** | `beat_markers.py` → `beats.csv`, then `resolve_markers.py` → timeline markers | cut to the markers |
| **Assembly** | rough cut of selects over the music bed | the real cut — pacing, emotion |
| **Colour** | — (Resolve's superpower is *yours*) | grade |
| **OBB / CBB** | generate opening/closing billboards in the couple's names (via `av-editor`) → title clip | place & time |
| **Captions** | Whisper → SRT → subtitle track (via `av-production`) | style/position |
| **Reels** | reframe to 9:16, beat-sync, burn captions | pick the highlight |
| **Render** | `resolve_render.py` — preset + queue | approve |

## Cut-to-music (the signature move for event edits)
```bash
python beat_markers.py song.wav --fps 30 --out beats.csv      # add --every 4 for downbeats only
# place the song at the timeline start (frame 0), Resolve open, then:
python resolve_markers.py beats.csv                           # --offset N if it starts later
```
Markers land on every beat (downbeats yellow, beats blue). Jump between them with ↑/↓ and snap your
cuts. **Tested:** detects tempo + beat frames from any song or clip audio (onset-locked, with an
onset-detect fallback for sparse/percussive tracks).

## OBB / CBB (opening & closing billboards)
The title sequences are the one piece code does best. Generate them **parameterised** — the couple's
or celebrant's names, the date, "The Wedding of…" — in a signature cinematic style using `av-editor`'s
`Billboard`, render to a **ProRes 4444 clip with alpha**, and drop it on the top track in Resolve.
OBB ~5–8s; CBB carries the thank-you / handles. (A quick title can also be Resolve's own Fusion
Text+.)

## What Claude can and can't do (honest)
- **Can:** ingest, organise, beat-markers, rough assembly, titles, captions, 9:16 reframe, batch transcode, render.
- **Can't:** choose the emotional takes, pace the ceremony, grade by eye, feel the song. Claude sets the table; you cook.

## Per deliverable
- **Wedding / cinematic film** — multicam sync, a beat-synced highlight + a full-ceremony timeline, OBB/CBB, your grade, ProRes/H.265 render.
- **Birthday / event** — faster music-driven assembly, captions, same title treatment.
- **Reels** — 9:16 highlight, beat-sync, burned captions, a hook in the first second (`ux-craft` / `ux-showcase`).

## Scripts (assets — run on your Mac with Resolve open)
- `beat_markers.py` — song → `beats.csv` (**tested in the workspace**)
- `resolve_markers.py` — `beats.csv` → timeline markers
- `resolve_ingest.py` — import folder → bin → assembly
- `resolve_render.py` — load preset + queue render

## Checklist
- [ ] Footage ingested + binned by scene; proxies if needed
- [ ] Music on the timeline; beat markers placed; cuts snapped to downbeats
- [ ] Your creative cut + colour grade done (Claude doesn't touch these)
- [ ] OBB + CBB in the couple's names, placed and timed
- [ ] Captions on reels; 9:16 reframe checked for headroom/safe-area
- [ ] Render preset matches delivery (film = ProRes/H.265; reel = 9:16 H.264)

## Notes
Resolve scripting API is stable across v18/19/20; scripts need Resolve open and the env set above.
The DaVinciResolveScript scripts can't be dry-run without Resolve, so refine them live once the Mac
is connected. Pairs with `av-editor` (OBB/CBB + motion inserts), `av-production` (ffmpeg/Whisper/
yt-dlp toolchain), and `capcut-handoff` (fast mobile/social finishing).
