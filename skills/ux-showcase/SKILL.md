---
name: ux-showcase
description: Turn a finished platform into a marketing/highlight reel and a hackathon or startup pitch, in the signature look. Use when the user wants a promo video, demo reel, product highlight, launch clip, screen-recording edit, or a pitch deck for a hackathon/investor/startup. Covers rendering HTML or React scenes to video (Hyperframes or Remotion), ffmpeg capture/export, and the pitch structure. The last phase of the lifecycle — after Build, Verify, Serve.
---

# Showcase — promo reel & pitch

The platform is built and shipped; now sell it. Two deliverables, both in the TWP signature so
they look like the product: a **highlight reel** (the product in motion) and a **pitch** (deck +
a short demo clip). Load `ux-foundations` for the tokens and `ux-motion-reel` for the motion
craft (frame anatomy, choreography, red→accent payoff). Pull the headline numbers and copy from
the real app, not placeholders.

## Pick the renderer (the decision is made for you)
| You want… | Use | Why |
|---|---|---|
| Fast agent-written scenes, no React/build, lightweight promo clips | **Hyperframes** (HeyGen, open-source, npm) | You write an HTML scene with CSS/JS animation; it captures frames in a headless browser → MP4. Least setup; ideal for "Claude, make the scene." |
| A richer, data-driven video product, reusable templates, a preview player | **Remotion** (React) | More power and a timeline, more boilerplate. **License caveat:** free for individuals and small companies; **bigger companies pay** — fine for a hackathon/solo, but budget for a license if the startup grows. |
| Just editing real screen captures together | **ffmpeg** alone | No scene engine needed — trim, concat, music, GIF (see `assets/ffmpeg-cheatsheet.md`). |
Default to **Hyperframes** for a quick highlight reel; reach for Remotion when you'll reuse a
templated video system across releases. ffmpeg is the glue under both (audio, GIF, compression).

For the full toolchain — sourcing (yt-dlp), capture, audio cleanup/loudness/voiceover, and
**captions** (Whisper → SRT, burn-in) — load **`av-production`**. Always caption a reel: most
social video plays muted.

## Highlight reel — structure (45–90s)
1. **Hook (0–3s):** the outcome in one line over a clean product shot ("Track every RDE document — geotagged, in seconds").
2. **Problem (3–10s):** the pain, fast — the old way (spreadsheets, lost paper).
3. **Demo (10–60s):** the real app in motion. Screen-capture the live platform (record at target aspect), then annotate in the signature: numbered pins, callout lines, the accent on the thing that matters, a cursor that moves with intent. Morph between screens, don't hard-cut.
4. **Proof (60–75s):** one real metric or a quote with a name + result.
5. **Close (75–90s):** logo, one-line value prop, the URL / CTA.
Format: **16:9 1920×1080** for a pitch screen / YouTube; **9:16 1080×1920** for social (reuse the ux-motion-reel frame anatomy). Signature look: near-black canvas, one accent, bold geometric headlines, mono for metrics. Muted-legible — assume it plays without sound in the room.

## Hackathon / startup pitch — deck skeleton
Ten slides, the signature applied (one accent, big numbers, one idea per slide, no bullet walls):
1. **Title** — product name + a one-line what-it-does.
2. **Problem** — who hurts and how much (a number).
3. **Solution** — your platform, one sentence + one screenshot.
4. **Demo** — embed the 60–90s highlight reel (or live demo; have the video as backup).
5. **How it works** — the architecture in 3–4 nodes (FastAPI/Laravel/Postgres/PostGIS as relevant), one diagram.
6. **Why now / why you** — the insight and your edge (security + geotagging expertise).
7. **Market / users** — who, how many, the wedge.
8. **Traction / validation** — pilots, users, a result; for a thesis, the RDE Office need it serves.
9. **Ask** — what you want (funding, a partner, the prize) — be specific.
10. **Close** — contact + the one line you want remembered.
Build it as a deck (a Slides artifact/type if the session offers one; otherwise .pptx via the
pptx skill, or a self-contained HTML slide page). Keep the signature tokens; export stills from
the reel (ffmpeg) for slide imagery.

## Maps in a showcase
If the platform has a geo angle (geotagging, PostGIS), a short map beat is a strong demo moment —
load `ux-maps` for a signature-styled GeoJSON map clip (points dropping, a route drawing, a
choropleth filling). Record it the same way and cut it into the demo section.

## Checklist
- [ ] Renderer chosen: Hyperframes (quick) / Remotion (templated, mind the license) / ffmpeg-only (captures)
- [ ] Reel: hook → problem → demo → proof → close, under ~90s, real numbers, signature look, muted-legible
- [ ] Captured the live app at target aspect; annotated in the signature; morphs not hard cuts
- [ ] Final encode once at CRF ~20, yuv420p, AAC audio; GIF ≤10s for README/hero
- [ ] Pitch: 10 slides, one idea each, demo embedded + live backup, specific ask
- [ ] Map beat added if the product is geo (ux-maps)
