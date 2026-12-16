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
| A richer, data-driven video product, reusable templates, a preview player | **Remotion** (React) | More power and a timeline, more boilerplate. For a fully editable, layered project with a localhost editor (Studio), use **`av-editor`** (ships a signature starter). **License caveat:** free for individuals and small companies; **bigger companies pay** — fine for a hackathon/solo, but budget for a license if the startup grows. |
| Just editing real screen captures together | **ffmpeg** alone | No scene engine needed — trim, concat, music, GIF (see `assets/ffmpeg-cheatsheet.md`). |
Default to **Hyperframes** for a quick highlight reel; reach for Remotion when you'll reuse a
templated video system across releases. ffmpeg is the glue under both (audio, GIF, compression).

For the full toolchain — sourcing (yt-dlp), capture, audio cleanup/loudness/voiceover, and
**captions** (Whisper → SRT, burn-in) — load **`av-production`**. Always caption a reel: most
social video plays muted.

## The Showcase Arc — the default story framework (45–90s)
The locked default, your six beats refined and timed. Each beat has a **job** and ends by opening
a small loop the next beat pays off — that's what holds attention. Plan it in `assets/storyboard.md`
first, then shoot and assemble with `av-production` (`produce.sh`).

| # | Beat | Job | Time | Technique |
|---|---|---|---|---|
| 1 | **Hook** | stop the scroll — the outcome or a bold claim, on a clean product shot | 0–3s | lead with the end result or a provocative line; no logo-first intro |
| 2 | **Core problem + reveal** | name the pain, then reveal your thing as the answer | 3–12s | agitate the real cost (lost paper, hours), then cut to the product as the turn |
| 3 | **How it works** | show the real app doing the job, in 2–3 clear steps | 12–55s | screen-capture live, annotate in the signature (pins, callouts, accent on what matters, intentful cursor); morph between screens, don't hard-cut; keep each step one idea |
| 4 | **The mind-blowing result** | the payoff — the "whoa" moment | 55–72s | one real metric, a before/after, or the finished output; let it land (a 1s hold) |
| 5 | **Outro** | who it's for + the one line to remember | 72–82s | restate the value in a sentence; signature title card |
| 6 | **Call to action** | one clear next step | 82–90s | one CTA only (try it / link / contact) — never three |

**Retention rules (why videos hold or lose people):**
- **First 3 seconds decide everything** — open on the result or the boldest claim, not a slow intro.
- **Open loops:** end each beat with a question the next answers ("but how?" → How it works).
- **One idea per beat**, one primary thing on screen; cut anything that doesn't move the story.
- **Pattern interrupts** every ~5–7s (a cut, a zoom, a new annotation) so attention resets.
- **Muted-legible:** captions + on-screen text carry it; assume no sound (av-production captions).
- **Re-hook at the midpoint** for longer cuts — a second "wait, it also…" beat.

**Better/alternative frameworks — pick by goal** (the Arc is the default; swap when the goal differs):
- **PAS** (Problem → Agitate → Solution) — simplest, great for a pain-driven product. The Arc is PAS with a bigger payoff beat.
- **BAB** (Before → After → Bridge) — show the grim before, the better after, then how you bridge. Strong for transformations.
- **AIDA** (Attention → Interest → Desire → Action) — marketing funnel framing for ads.
- **StoryBrand** (customer is the hero, you're the **guide**) — best for brand/pitch films: frame the *client* as the hero with a problem, your product as the guide that gives them the win. Reframe the Arc's beats so the user, not the product, is the protagonist.
- **Hook–Retain–Reward** (short-form/retention) — for reels/TikTok: a 1–2s hook, constant small payoffs, a final reward + CTA; heavier pattern interrupts, under 30s.
Default to the **Showcase Arc** for a product demo/launch; use **StoryBrand** when selling the vision (pitch), **Hook–Retain–Reward** for social shorts.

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
