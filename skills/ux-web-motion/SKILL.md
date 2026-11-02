---
name: ux-web-motion
description: Add motion to a real website or app page in the signature's restrained, engineered style — scroll-triggered reveals, hero and section entrances, page/route transitions, and tasteful hover/parallax — fast, purposeful, and reduced-motion-safe. Use when animating a page, landing section, hero, or route change for the owner's own signature work (the default). For bold animated-background / heavy-3D marketing work use ux-web-motion-expressive instead. Pairs with ux-foundations for the motion tokens.
---

# Web motion — signature (restrained)

This animates a **live page** (not a video — that's `ux-motion-reel`/`ux-showcase`, and not a
single component — that's `ux-components`). The signature rule: **motion explains, it never
decorates.** Fast, purposeful, invisible when right. Use the motion tokens from `ux-foundations`
(`--twp-dur-*`, `--twp-ease`), animate **opacity + transform only**, and always honor
`prefers-reduced-motion`. Scale the amount to the project's **Motion dial** in `DESIGN.md`
(1 = near-still, this skill tops out around 3).

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| Purpose | motion shows cause→effect or guides the eye; if it does neither, cut it |
| Properties | `opacity` + `transform` only (GPU-friendly); never animate layout (width/top/height) |
| Entrance timing | **200–400ms**, ease-out; stagger siblings **~50–60ms** |
| Scroll reveal | fade + rise **~16–24px**, **once** (don't re-trigger on scroll-up); start when ~15% in view |
| Hover/press | **<100ms** feedback; no bounce in product UI |
| Page / route transition | **150–250ms** cross-fade or a short shared-element move; never a full-screen wipe |
| Parallax | subtle only (background drifts a few px slower); off on mobile and on reduced-motion |
| Reduced motion | `@media (prefers-reduced-motion: reduce)` → no transforms, instant or a plain fade |
| Performance | nothing janky — keep to 60fps; lazy-init below-the-fold animations; no layout thrash |
| Tooling | CSS + the native **IntersectionObserver** / **View Transitions API** first; reach for a library only when choreography needs it |

## Patterns (how to do each)
- **Scroll reveal:** `IntersectionObserver` adds an `in-view` class → CSS transitions `opacity 0→1` + `translateY(16px→0)` over `--twp-dur-enter`. Observe once, then `unobserve`. Honor reduced-motion by skipping the transform.
- **Hero entrance:** headline → subhead → CTA → visual, staggered ~60ms, on load (not scroll). Keep it under ~800ms total; the page must feel usable immediately.
- **Section entrances:** same reveal, one per section as it enters; don't animate everything at once.
- **Route/page transition:** the **View Transitions API** for a clean cross-fade or shared-element move (e.g. a card that grows into its detail page); fallback to a 150ms opacity fade where unsupported.
- **Hover:** lift/scale per `ux-components` (card ~8px, image ~1.05 inside overflow-hidden) — transform only, <150ms.
- **Micro-signals:** a number counting up, a progress ring, a checkmark on copy — small, once, meaningful.

## Tooling (pick the lightest that works)
1. **CSS + IntersectionObserver + View Transitions API** — default; zero deps, fast.
2. **Framer Motion** (React) — when you need orchestration/variants/layout animations in a React app.
3. **GSAP + ScrollTrigger** — when scroll choreography gets complex (pinning, scrubbed timelines). Powerful; use deliberately.
Keep the dependency count honest — most signature pages need only #1.

## Checklist
- [ ] Every animation explains or guides; nothing purely decorative
- [ ] opacity + transform only; 60fps; below-the-fold lazy-init; no layout animation
- [ ] Reveals fire once, ~200–400ms ease-out, stagger ~50–60ms, start ~15% in view
- [ ] Hover <100ms, no bounce; route transitions 150–250ms, no full-screen wipe
- [ ] Parallax subtle, off on mobile; `prefers-reduced-motion` path gives a plain fade / no transform
- [ ] Lightest tooling that works (CSS/IO/View Transitions before a library)
