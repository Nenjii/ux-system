---
name: ux-web-motion-expressive
description: Build bold, showy web motion for marketing and client sites that want to wow — animated and interactive backgrounds, parallax, scroll-scrubbed timelines, WebGL/3D (Three.js / React Three Fiber), shader effects, and big hero animations. Use when a client or a marketing/launch site explicitly wants an expressive, high-impact animated look (the motionsites.ai gallery territory). For the owner's own restrained signature work use ux-web-motion. Pairs with ux-foundations for color/token discipline even when the motion is loud.
---

# Web motion — expressive (showy)

The deliberately loud sibling of `ux-web-motion`, for marketing/launch/client sites that want
impact. Motion leads here instead of staying invisible — but it's still **engineered, not
chaotic**: the signature's token discipline (one accent family, type, spacing) and accessibility
floor still apply, so "expressive" means high-impact, not sloppy. Treat this as a **high-Variance,
high-Motion** direction; set those dials in `DESIGN.md` and use it on purpose, per project — not
as the owner's default.

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| When to use | marketing/landing/launch/client "wow" sites only; **never** a dense app, dashboard, or data tool |
| Still non-negotiable | `prefers-reduced-motion` gives a calm static version; keyboard still works; **content readable without the effect**; contrast still passes |
| Performance budget | hero/3D is **lazy-loaded and code-split**; pause off-screen; cap devicePixelRatio; target 60fps on mid-range, degrade on low-power |
| Mobile | heavy 3D/parallax **downgraded or swapped** for a static poster/video; never ship a phone-melting hero |
| Color | even when loud, stay in the accent family + neutrals; avoid rainbow unless the brand demands it |
| Fallback | a **poster image / plain section** when WebGL is unsupported or the device is weak |
| Loudness ceiling | one or two hero moments, not every section screaming; let the eye rest |

## Patterns
- **Animated backgrounds:** gradient mesh, flowing noise/shader, particle field, or a looping canvas — behind readable content with enough contrast. Prefer a **shader or canvas** over a heavy video for crispness + file size; provide a static poster fallback.
- **Interactive backgrounds:** react to cursor/scroll (a subtle warp, particles that follow) — throttle to animation frames, disable on touch.
- **Scroll-scrubbed timelines:** **GSAP ScrollTrigger** to pin a section and drive an animation by scroll position (a product rotating, text assembling). Scrub, don't autoplay; keep the pinned region short.
- **Parallax / layered depth:** multiple layers at different scroll speeds for a 3D feel; keep text layers legible and still.
- **WebGL / 3D:** **Three.js** or **React Three Fiber** for a 3D hero/product. Lazy-load, suspend, pause when off-screen, cap DPR, and ship a poster fallback. This is the biggest-impact and biggest-cost tool — budget for it.
- **Shaders:** GLSL for mesh gradients, distortion, grain — gorgeous and cheap on the GPU if kept simple; a flat-color fallback for no-WebGL.
- **Big hero reveals:** large type assembling, a masked wipe, a line-draw — one strong moment, then calm.

## Tooling
- **GSAP (+ ScrollTrigger)** — the workhorse for scroll-scrubbed and timeline choreography.
- **Three.js / React Three Fiber (+ drei)** — 3D scenes and product renders.
- **Framer Motion** — orchestrated reveals and layout animation in React.
- **Canvas / WebGL shaders** — backgrounds and effects without a heavy DOM.
- `ffmpeg` to make a **poster/loop video** fallback from a captured scene (ties to `ux-showcase`).

## The honest trade-offs (say these to the client)
Expressive motion costs **bundle size, battery, and build time**, and risks accessibility and SEO
if done carelessly. It wins on first impression and brand feel. Worth it for a launch or a
portfolio; wrong for a tool people use daily. Always ship the reduced-motion and no-WebGL
fallbacks, or it breaks for a real slice of users.

## Checklist
- [ ] Used only on a marketing/wow site, not an app/dashboard; one or two hero moments, not every section
- [ ] Reduced-motion → calm static version; keyboard works; content readable without the effect; contrast passes
- [ ] Heavy 3D/background lazy-loaded + code-split, paused off-screen, DPR capped, 60fps target
- [ ] Mobile gets a downgraded/static version; poster/plain fallback when WebGL unsupported
- [ ] Stays in the accent family; loud ≠ messy
- [ ] Client told the bundle/battery/a11y/SEO trade-off and signed off
