---
name: ux-style-directions
description: Shift the signature to a named look without abandoning it — minimalist, editorial, high-end/luxe, brutalist, neo-brutalist, playful, technical, and the morphisms (glassmorphism, neumorphism, claymorphism, aurora/gradient-mesh, skeuomorphism, flat/material, bento) — each as token deltas over the base TWP signature, with the accessibility caveats of each. Use when a project needs a different feel than the default (a client brand, a marketing site, a luxury or trendy look), or when the DESIGN.md style direction is not "default". Always layer over ux-foundations tokens, never replace them.
---

# Style directions

The signature (`ux-foundations`) is the default and the spine. A direction is a **small set of
token overrides** on top of it — the structure, spacing logic, states, and a11y floor stay
identical, so every project is still recognizably yours; only the surface character changes. Set
the chosen direction in `DESIGN.md`, then apply its overrides to `signature.css` (or a
`:root[data-dir=…]` block). Keep the override set small — if you're changing more than a handful
of tokens, you've left the signature.

Scale the amount of change by the **Variance dial** in DESIGN.md (1 = barely, 5 = fully the look).

> **The a11y floor never moves.** Whatever the look, contrast still passes (4.5:1 / 3:1),
> focus is still visible, and nothing is conveyed by color alone. Two looks below (neumorphism,
> glassmorphism) are famous for breaking this — their notes say how to keep them honest.

## default (TWP)
The signature as-is: light-first (dark mode available), engineered, one blue accent (swappable), borders over shadows, 13/32/−0.01em, snappy.

## minimalist
- Fewer surfaces: collapse to `--twp-canvas` + one `--twp-surface-1`; drop `--twp-surface-2/3` usage.
- More air: step density **down** (row 40px, space scale ×1.25), generous outer padding.
- Accent even rarer — primary action only; selected = border, not fill.
- Radius smaller/sharper (`--twp-r-1/2` only). Motion near-still (dial 1–2).

## editorial
- Light default theme; a **display typeface** as the second font for headings (serif or a strong grotesk), body stays the UI font ≥16px, line length ~66.
- Wider type scale (big headlines ~2.5–3×), generous whitespace, 12-col grid with an asymmetric 3:9 / 8:4 rhythm.
- Accent used as a text/underline highlight, not fills.

## high-end / luxe
- Near-black canvas + a warm off-white text; one restrained metallic-ish accent (desaturate further, ~10%).
- Large radius on hero surfaces (`--twp-r-5`), hairline borders only, lots of negative space.
- Slow, deliberate motion (enter 300ms, generous ease); one stacked soft shadow permitted on the single hero element (light mode). Typography does the work; color stays quiet.

## brutalist
- Pure structure: heavier borders (`--twp-border-strong`, 1–2px, high contrast), zero radius, no shadow ever.
- Mono or a single grotesk at two weights; left-aligned everything; visible grid.
- Accent is loud and flat; states are sharp (instant, no ease). High Variance by nature — use intentionally.

## playful
- Light theme, a brighter accent + one secondary hue (the only place a second color is allowed), rounder radius (`--twp-r-4/5`).
- Springy motion permitted (overshoot OK here), slightly larger tap targets, friendly microcopy.
- Keep hierarchy and a11y strict so it reads as designed, not noisy.

## technical / developer
- The signature, pushed denser: row 28–32px, mono for all data/metrics, more tabular numbers, keyboard shortcuts shown next to actions, command palette prominent.
- Accent reserved for state (running/selected); everything else grey. Charts over decoration.

## neo-brutalist
- Distinct from plain brutalist: bright flat colors (a bold accent + one or two more), **thick black borders** (2–3px), hard **offset drop-shadows** (e.g. `4px 4px 0 #000`, no blur), zero-to-large radius chosen deliberately.
- Chunky buttons, visible structure, slight intentional "unpolished" feel. High Variance by nature. Keep contrast high (it usually is) and motion snappy.

---

## The morphisms
Surface-treatment looks. Each is a **delta on the surface/border/shadow tokens only** — structure
and spacing stay the signature. Most are light-mode-friendly; several carry real a11y/perf costs,
flagged below.

## glassmorphism
- Frosted translucent panels: `background: rgba(surface, 0.6)` + `backdrop-filter: blur(12–20px)` + a 1px light border + a soft shadow, over a **colorful or image background** (the blur needs something behind it to work).
- **Caveats:** text on glass often fails contrast — put text on a near-solid inner layer, not directly on the blur; `backdrop-filter` is GPU-cost (limit the number of glass layers, avoid on long scroll lists) and needs a fallback (solid surface) where unsupported; provide a reduced-transparency path. Best for one hero card / nav bar, not a whole dense UI.

## neumorphism (soft UI)
- Monochrome; elements extrude from the same-color background using **dual shadows** (a light top-left + a dark bottom-right): `box-shadow: -6px -6px 12px var(--light), 6px 6px 12px var(--dark)`.
- **Serious caveat:** by design it is **low-contrast and fails WCAG** — borders and states are nearly invisible. Use only for a decorative accent (a single toggle, a hero widget), never for primary controls or forms, and add a real focus ring + a bordered state so it stays operable. Usually the wrong call for a product; include it knowingly.

## claymorphism
- Puffy, rounded, friendly 3D: large radius (`--twp-r-5`), a soft inner highlight + two outer shadows (one tight dark, one soft colored), pastel or bright fills.
- Good for playful/kids/consumer apps. Lighter a11y risk than neumorphism if you keep enough contrast on text and borders. Pairs with the **playful** direction.

## aurora / gradient-mesh
- Soft glowing multi-stop gradients (blurred radial blobs, mesh gradients) as backgrounds behind a clean, mostly-flat UI. The accent family lit up; content stays on solid surfaces above it.
- Cheap and gorgeous via CSS/SVG/shader (ties to `ux-web-motion-expressive` if animated). Keep text off the busy areas; ensure contrast where content sits.

## skeuomorphism
- Real-world textures and materials (paper, leather, metal), realistic shadows, tactile controls. Niche/retro or a branded moment. Heavy assets; use sparingly and keep interactions obvious. Rarely the whole UI today.

## flat / material
- The opposite of the morphisms: solid fills, clear elevation via flat shadow steps (Material) or none (pure flat), bold color, no translucency or faux-3D. Safe, conventional, accessible. A fine fallback when a client wants "clean and familiar" — essentially the signature with Material's elevation model instead of borders.

## bento
- A layout treatment more than a skin: a grid of rounded cards of varying sizes (the "bento box"), each a self-contained module. Combines with any look above (glass-bento, flat-bento). Great for feature showcases and dashboards; keep the grid aligned (ux-foundations) and one focal tile.

---

## Picking one (quick guide)
- Owner's own work / tools / dashboards → **default** signature (or **minimalist** / **technical**).
- Client marketing "clean & trusted" → **flat/material**, **minimalist**, or **editorial**.
- Client wants "wow / trendy" → **glassmorphism**, **aurora**, **neo-brutalist**, or **bento** (+ `ux-web-motion-expressive`).
- Luxury / premium → **high-end/luxe**.
- Consumer / playful → **claymorphism** + **playful**.
- Avoid as a primary UI → **neumorphism** (decorative only), heavy **skeuomorphism**.

## Checklist
- [ ] Direction recorded in DESIGN.md; overrides applied as a small delta, not a rewrite
- [ ] Structure, spacing logic, states unchanged; **a11y floor held** (contrast, focus, not-color-alone)
- [ ] Glass: text on a solid inner layer, blur layers limited, fallback + reduced-transparency path
- [ ] Neumorphism only decorative, with a real focus ring + bordered states; never for forms/primary controls
- [ ] backdrop-filter / shaders / heavy assets have a fallback and don't tank performance
- [ ] At most ~2 typefaces; extra hues only where the look calls for it (playful, neo-brutalist, aurora)
- [ ] Variance dial matches how far the look actually went
