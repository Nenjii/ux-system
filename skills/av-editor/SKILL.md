---
name: av-editor
description: Build video as an editable, layered project — a real editor on localhost, not a flat MP4: Remotion + Remotion Studio (timeline, live preview, props panel). Covers opening/closing billboards, kinetic typography, motion tracking, background removal/matting, transitions, animated captions, and audio-reactive motion, with render presets (16:9 / 9:16 reel / 1:1). Use when the user wants to keep editing a video, see all the layers/text/transitions, or wants an actual video-editor workflow. Ships a signature starter. Pairs with av-production, ux-showcase, ux-motion-reel, ux-craft.
---

# av-editor — an actual video editor, on localhost

The idea that makes this work: **a video is a project, not a flat file.** When the video is a
project, every layer, text element, and transition stays visible and editable — by the user *and*
by you — instead of being baked into pixels. The project renders to MP4 when it's done, but it's
never "locked."

The engine is **Remotion** (video as React code) and the editor is **Remotion Studio**, a real
editor served on `localhost`: a timeline, a scrubbable preview, and a props panel for live edits.
A starter project in the TWP signature ships in `assets/scaffold/` — it is type-checked and
render-verified.

> Not a mouse-only NLE (Premiere/CapCut). It's collaborative: the timeline is code *and* a visual
> Studio. To hand off to a real NLE, export FCPXML/OTIO instead (but that gives up edit-together).

## Start — the localhost editor
```bash
cp -r <this skill>/assets/scaffold my-video && cd my-video
npm install
npm run studio     # → http://localhost:3000  (timeline · preview · editable props panel)
```
Edit `src/*` and it hot-reloads; change title/CTA/accent/captions live in the props panel (powered
by the zod schema in `src/Root.tsx`). `localhost` runs on the user's own machine — scaffold there,
not in the cloud container.

## The paradigm (locked decisions)
| Concern | Locked choice |
|---|---|
| Format | a **Remotion project** (React + TypeScript). For pure flat-file toolchain ops (cut, transcode, loudnorm), use `av-production` instead |
| Layers | `<Sequence>` / `<TransitionSeries.Sequence>`; the timeline is **frames @ fps** (default 30fps) |
| Editable inputs | a **zod schema** → Studio's props panel; use `zColor()` for colour pickers |
| Signature | `src/signature.ts` tokens mirror `ux-foundations/signature.css` — one source of truth for the look |
| Video playback | `<OffthreadVideo>` for footage (frame-accurate), `<Img>` for stills, `<Audio>` for sound |
| Render | H.264, CRF 18; presets for 16:9, **9:16 reel**, 1:1 (see `package.json` scripts) |

## Features — each a locked how-to

### Opening & closing billboards (bumpers)
Full-screen title/CTA cards — the **Hook** and **Outro/CTA** of the Showcase Arc (`ux-showcase`),
as a reusable `Billboard` component (`src/components.tsx`): dark signature canvas, kinetic title, an
accent rule that wipes in, optional kicker + CTA. Put one at the start and one at the end, joined to
the content by transitions. Keep them ~2–2.5s; the CTA billboard carries the handle/URL.

### Kinetic typography
`KineticText` splits a line into words and staggers each with a **spring, ease-out, 3-frame offset**
— the motion rules from `ux-craft` §6 / `ux-web-motion` (entrances < 300ms, no linear motion). For
letter-by-letter, split on characters; for counters, `interpolate` a number; for text-on-path use
`@remotion/paths`. Measure text with `@remotion/layout-utils` to avoid overflow.

### Motion tracking (follow a subject)
Pin text/graphics to something moving in the footage.
1. **Extract the track** → `assets/motion-track.py` (OpenCV **CSRT**, no GPU):
   ```bash
   python motion-track.py footage.mp4 --bbox X,Y,W,H --out public/track.json
   ```
   It emits per-frame positions, normalized 0..1 (resolution-independent).
2. **Drive the overlay** → `TrackedOverlay` reads `track.json` and follows the point.
- CSRT needs a **textured** subject; it drifts on flat/featureless targets.
- For hard tracks (occlusion, fast motion, long clips, multiple points) use **CoTracker3**
  (`facebookresearch/co-tracker`, current SOTA point tracking) — run it, then write the same
  `track.json` shape (`{fps,width,height,track:[{frame,nx,ny}]}`) so the overlay is unchanged.

### Background removal / matting
Separate the subject from its background, then composite over any signature background.
- **First-party:** `@remotion/video-matting` → `scripts/matte.mjs` produces a transparent
  `foreground.webm`; drop it in with `<OffthreadVideo>` over your background layer. Needs a GPU
  (ONNX WebGPU); models `modnet` / `ben2-base`.
- **Fallbacks (no GPU):** `@imgly/background-removal` (per-frame, CPU), `rembg` (Python per-frame),
  or a **green-screen chroma key** if shot on green (ffmpeg `colorkey` / a Remotion key shader).
- Confirm the exact `@remotion/video-matting` API for the installed version — it's new and moving.

### Transitions
`@remotion/transitions`: `fade`, `slide`, `wipe`, `clockWipe`, `flip`, plus custom presentations;
`linearTiming` or `springTiming`. Keep scene transitions 10–15 frames; don't bounce everyday cuts
(`ux-craft` §6). Transitions overlap, so total duration = Σ sequences − Σ transitions.

### Animated captions
- **Spoken-word video** → local transcription: `@remotion/install-whisper-cpp` +
  `@remotion/captions` to get timed cues, then render them in the styled `Captions` layer.
- **Type/music-driven video (no voiceover)** → caption **from the script**, not Whisper
  (the `av-production` rule). Edit cues directly in the props panel.
Style: high-contrast, 1–2 lines, safe-area aware (`ux-usability` i18n/RTL if localized).

### Audio & audio-reactive motion
`<Audio>` for music/VO; `@remotion/media-utils` `getAudioData` + `visualizeAudio` to drive
waveforms, beat-synced scale pulses, or cut-on-beat. Duck music under VO (the `av-production`
loudnorm/ducking chain can pre-process the track before import).

### Stills, Ken Burns, data-driven
`<Img>` + slow `interpolate` pan/zoom for photo sequences (the Visayas-trip style). Parametrize the
composition via props and render **many variants** with `--props` (personalized reels, per-client
cards) — the batch superpower of code-as-video.

## Render & deliver
```bash
npm run render        # 1920×1080 MP4
npm run render:reel   # 1080×1920 vertical (IG/TikTok)
npm run render:square # 1080×1080
npm run still          # thumbnail PNG
# variant: remotion render MainVideo out/a.mp4 --props='{"title":"..."}'
```
Hand the finished reel to `ux-showcase` for the promo arc, or `av-production` for final transcode/
platform muxing.

## av-editor vs av-production vs ux-showcase vs resolve-editor/capcut-handoff
- **av-editor** — the video is a project you keep editing; you need layers, text, transitions, a real editor. Best for UI/motion-graphics, explainers, data-driven and title/OBB-CBB work.
- **resolve-editor / capcut-handoff** — editing **real event footage** (weddings, birthdays, cinematic, reels). av-editor is the *wrong* tool for cutting hours of footage; use `resolve-editor` (Claude drives DaVinci Resolve) or `capcut-handoff` (CapCut). av-editor still generates the OBB/CBB titles those edits import.
- **av-production** — pure ffmpeg/whisper ops on existing flat files (cut, clean audio, burn-in, transcode, yt-dlp sourcing).
- **ux-showcase / ux-motion-reel** — the *narrative and format* (Showcase Arc, 9:16 explainer); av-editor is *how you build them editably*.

## Checklist
- [ ] Project scaffolded in the signature; Studio opens on `localhost`
- [ ] Opening + closing billboards; transitions (10–15f) between scenes
- [ ] Kinetic title: word/letter stagger, ease-out, < 300ms
- [ ] Captions present (script-sourced or Whisper), styled, safe-area aware
- [ ] Tracking / matting used only where the shot needs it (not by reflex)
- [ ] Editable props (title / CTA / accent / captions) exposed in the zod schema
- [ ] Render preset matches the destination (16:9 / 9:16 / 1:1)
- [ ] Every value comes from `signature.ts` — no hardcoded look

## Notes
**Remotion license:** free for individuals and small companies; **bigger companies pay** (same
caveat as `ux-showcase`) — fine for solo/freelance/hackathon work, but budget for a license if a
client is a large company.

Remotion (remotion.dev, ~v4.0.5xx); `@remotion/video-matting`, `@remotion/transitions`,
`@remotion/captions`, `@remotion/media-utils`, `@remotion/google-fonts`. CoTracker3
(facebookresearch/co-tracker) and OpenCV for tracking. The scaffold loads Inter from Google Fonts on
first render (needs network) — self-host the font for fully offline/CI renders.
