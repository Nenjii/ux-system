---
name: ux-motion-reel
description: Produce a 9:16 motion explainer about a UX or design pattern — a short reel, a vertical slide, or a seminar demo in the designmotionhq "engineered" style. Use when making a reel, short video, vertical slide, or social clip that teaches one UI/UX pattern, or planning a pattern-per-episode series. Pairs with ux-foundations for the visual tokens.
---

# Motion explainer (reel / slide / seminar)

Load `ux-foundations` for the visual tokens. The format is "one pattern, one video, one
takeaway" — a realistic UI mockup that transforms from a red "before" to a accent "fix", with
exact numbers on screen. Readable on mute.

## Format
9:16 vertical, 1080×1920, **30–45s**, 5–6 beats of ~5–7s + an outro. Near-black canvas
(`#121212`) + a faint 1px/4% square grid + a soft radial accent glow behind the mockup.
**Red = problem/before, accent = fix/after** (the color flip is the payoff). Bold geometric sans
for headlines; **monospace** for metrics / code / token values. The mockup is ~70% width, centered.

## Frame anatomy (top → bottom)
1. **Eyebrow pill** (mono): `PATTERN 01 · HOLD`, `TELL 03 · HIERARCHY` — red while the problem shows, accent when fixed.
2. **Headline** — a claim in 3–6 words ("Borders, not shadows.", "Red is a budget."); two-tone with the key phrase in the accent.
3. **Hero mockup** — the live UI.
4. **Annotation layer** — numbered pins (1–5), callout lines, dimension tags (`13 px`, `32 px`, `16→8`, `#121212`), before/after labels.
5. **Proof widget** (optional) — a meter/counter/token table ("RED ELEMENTS 6 → 1", a 0–300ms hold slider, timing bars with 300ms struck out).
6. **Takeaway chip** — one bordered line ("Release early — nothing fires."; mono spec `13 px · 32 px rows · -0.01em`).
7. **Progress** — dots or `decision 2/5`, `5 tells · 5 fixes`.

## Story structures that perform
- **"N tells, N fixes":** "Your dashboard looks AI-made." → each tell red + pins → morph to accent fix → clean screen + CTA.
- **"Reverse-engineered: <app>":** "Five decisions. No designer." → one decision per beat with exact numbers.
- **"<Thing> is a system":** 6 patterns → recap grid → CTA.
- **Single-rule transformation:** one live before/after morph ("Under 640px: cards").
- **Teardown / mistake N/5:** wrong vs right side by side, red label vs accent label.

## Choreography
**Morph, don't cut** — keep the same mockup and transform it (gradient fades to flat, 4 tiles
reflow to 1+3, shadows dissolve to borders). Pins pop in sequence (scale 0.8→1, 150–200ms,
stagger ~120ms); callout lines draw on; strike-through the bad version; counters tick (0→48ms,
6→1); a highlight sweep crosses a table; the cursor is a character ("clicked in 0.4s — read
nothing"); the chip flips red→accent at the moment of the fix. Per beat: 0.5s headline → 1s
problem → 2–3s annotate → 1s morph → 1s hold.

## Outro & caption
Recap grid (2×3 / 2×2 cards: icon + name + 6-word rule); a CTA pill + a save line; minimal
brand mark. Caption's first line restates the hook, then hashtags
(#uidesign #uxdesign #frontend #motiondesign). Headlines are **principles** — short, declarative
("Scroll is state.", "Copy needs proof.").

## Production stack
Code-first: build the mockup in HTML/CSS or React with `ux-foundations` tokens, animate with
GSAP / Framer Motion / CSS, then render to video with **Hyperframes** (HTML scene → MP4, open,
lightest for agent workflows) or **Remotion** (React, richer, but *free only for individuals/small
companies* — larger ones pay). `ffmpeg` does audio, GIF, and final compression. Design-first:
Figma + Smart Animate → After Effects / Rive / Jitter. Keep a reusable template: grid background,
eyebrow chip, headline, takeaway chip, progress dots, outro grid.

**This skill teaches a *pattern* (a UX concept).** To promote a *finished product* — a marketing
reel or a hackathon/startup pitch — use `ux-showcase`, which reuses this frame anatomy and
choreography over real screen captures.

## Checklist
- [ ] Hook headline is a claim, ≤6 words, readable in 1s
- [ ] One pattern per beat, numbered
- [ ] Red = problem, accent = fix, consistently
- [ ] Real numbers on screen (px, ms, hex, counts)
- [ ] Same mockup morphs; minimal hard cuts; takeaway chip every beat
- [ ] Recap grid + CTA at the end
- [ ] Works on mute; text inside safe area (avoid the bottom ~20%)
