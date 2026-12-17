---
name: ux-foundations
description: The signature design system and build algorithm behind every project — the owner's house style as real code (tokens, color, type, spacing, motion, a11y) plus a locked decision table so no fork gets re-researched, and the Design → Build → Verify → Serve lifecycle. Load this FIRST whenever building, designing, auditing, or shipping any app, website, system, dashboard, or landing page, or setting up a project's design system. The other ux-* skills build on the tokens and decisions defined here.
---

# The Signature — foundations, algorithm & lifecycle

This is the owner's **signature design system**: one house style, applied the same way to every
app, site, and system they build, so the work is consistent and recognizably theirs. It is also
an **algorithm** — at each design fork the choice is already made, recorded below, so there is no
re-researching "the best X." Build from it; don't deliberate.

Everything is a strong default you can retune in one place. The theme lives as real code in
`assets/` next to this file:
- `assets/signature.css` — the tokens as CSS custom properties (`--twp-*`). Works in React, Laravel/Blade, or static HTML. Light default + dark override.
- `assets/tailwind.preset.js` — the same tokens as a Tailwind preset (`bg-canvas`, `rounded-card`, `text-ink-2`, …).
- `assets/DESIGN.template.md` — the per-project contract. Copy to the repo as `DESIGN.md`.

> **Rename to make it yours.** The signature is "TWP" with a `--twp-` token prefix as a placeholder.
> Change the prefix and the values in `signature.css`/`tailwind.preset.js` once; everything follows.

## The lifecycle (every project)
1. **Design Read** — write the one-liner + three dials into `DESIGN.md` (template in assets). If the request is a vague "build me a dashboard," ask exactly one clarifying question (who it's for), then proceed.
2. **Blueprint** — `ux-blueprint`: map the skeletal blocks (site map + a labeled block skeleton per page + per-block content intake), show the client the grey-box wireframe, and get sign-off on structure **before** any design. Record the approved skeleton in `DESIGN.md`. (Skip only for a small change to an existing page.)
3. **Tokens** — drop `signature.css` (+ the Tailwind preset if using Tailwind) into the project; apply any `DESIGN.md` overrides. Load `ux-style-directions` if the project picks a non-default look.
4. **Build** — pour design + real content into the approved blocks. Load the skill for what you're making: UI (`ux-components`, `ux-forms`, `ux-overlays`, `ux-data-table`, `ux-feedback`, `ux-landing-page`, `ux-portfolio`, `ux-maps`) and the engineering tier (`app-validation`, `app-data`, `app-guardrails`; `ux-realtime` for live data, `ux-offline` for PWA/offline). For page motion use `ux-web-motion` (restrained default) or `ux-web-motion-expressive` (showy). Every value comes from the tokens. Run `ux-usability` as you go, and `ux-craft` as a final polish pass to strip AI-slop tells and add the human details.
5. **Harden** — `app-security` (secure by default) + `app-guardrails` (errors, edge cases, failure modes). The signature's spine, not an afterthought.
6. **Verify** — run the audit below; for a live render use `ux-verify` (breakpoints + a11y + optional performance budgets). Report findings as `file:line — rule — the value — the fix`.
7. **Serve** — build and ship per `DESIGN.md`'s stack (`ux-serve`); set the secure headers from `app-security`; wire production monitoring + a rollback path (`app-observability`).
8. **Showcase** (when selling it) — a marketing/highlight reel and a hackathon/startup pitch in the signature (`ux-showcase`); add a map beat with `ux-maps` if the product is geo.

## The algorithm — locked decisions (don't re-research)
When you hit one of these forks, this is the answer. Override in `DESIGN.md` only for a real reason.

| Fork | Locked choice |
|---|---|
| Background / text | **white** `--twp-canvas` / **near-black** `--twp-text-1` (light default; dark mode flips to near-black canvas + off-white text); never pure #000/#FFF; hierarchy via opacity |
| Accent colors | **one** accent, used twice (primary action + selected); status = grey icon, not a colored pill |
| Red | budget of ~1 per screen, destruction/errors only |
| Depth | light = soft stacked shadow (blur≈2×distance); dark = 3 surface values + 1px/8% border, no shadow; hover changes the value |
| Radius | scale 4/8/12/16/24; nested = outer − gap |
| Type | UI 13px / rows 32px / −0.01em, weights 400·600; content ≥16px; line ~70; **≤2 typefaces** |
| Numbers | tabular, right-aligned |
| Spacing | 4px grid; 16px icons; outer padding ≥ inner; button padding H≈2×V |
| Grid | 12 columns → 6 → 4 → 1; breakpoint 640px |
| Nav | mobile = bottom tabs (3–5); desktop = persistent sidebar; never a hamburger for primary nav |
| Primary action | exactly one per view (Von Restorff) |
| Overlay | ask "does it block?" → modal only for critical/destructive; else sheet (mobile) / popover / drawer |
| Loading | <300ms show nothing · skeleton (known shape) · spinner (<3s unknown) · progress (>3s, known %) · optimistic for reversible |
| Feedback budget | respond within 400ms (Doherty) |
| Validation | on blur, then live after an error; green check on success; submit re-checks all + error summary; server always validates |
| Destructive | undo + visible countdown (modal/type-to-confirm only if irreversible); danger zone last |
| Autosave | debounce ~800ms, honest state machine, offline queue |
| Toasts | bottom-right desktop / top mobile, ≤3, severity timing, hover-pause, icon + color |
| Motion | feedback <100ms, transitions ~150ms, exits faster than entrances, no overshoot, reduced-motion respected |
| Table | the six decisions (see ux-data-table) |
| Below 640px | tables → cards; single column; actions in thumb reach |
| Default stack theme | `signature.css` + Tailwind preset; components from shadcn/Radix styled to the tokens, or hand-built |

## Engineering tier — stack defaults (the algorithm, below the surface)
The signature isn't only how it looks; it's how it's built. These are the locked engineering
defaults so the data, validation, and security are decided too. Detail lives in the `app-*` skills.
| Fork | Locked choice | Skill |
|---|---|---|
| Validation | one schema, client for UX + **server for trust**, allowlist, strict parse | `app-validation` |
| Database | PostgreSQL (+PostGIS for geo); migrations always; parameterized queries; constraints in the DB; soft-delete backs undo | `app-data` |
| Errors / edge cases | handle every state; error boundaries; timeout+backoff; fail safe; friendly error + id, detail logged | `app-guardrails` |
| Security | secure by default (OWASP): authorize every action+object, hash passwords, encode output, secure headers, secrets out of the repo | `app-security` |
| Rendering strategy | decide **per route, not per app**: static/marketing → **SSG** (or **ISR** if it changes); content that needs SEO + freshness → **SSR/ISR**; app behind login → **CSR/SPA** (or **RSC** on Next); realtime/dashboard → CSR + `ux-realtime` | `ux-foundations` |
| Client state | **server data → TanStack Query** (cache, retry, invalidation — not a global store); **UI/client state → Zustand** (small, unopinionated); **shareable state → the URL**; lift only as far as needed | `ux-feedback`, `app-data` |
| Realtime | **poll** (simple, low-frequency) → **SSE** (one-way server→client stream) → **WebSocket** (bidirectional/presence); reconnect with backoff; optimistic write + reconcile on echo | `ux-realtime` |
| Offline / caching | add a **PWA + service worker** only when install/offline matters; **app shell cache-first**, **data network-first with SWR fallback**; honest offline UX, queue writes, reconcile on reconnect | `ux-offline` |
| Performance budget | **LCP < 2.5s · INP < 200ms · CLS < 0.1**; initial JS ≤ ~170KB gz; images sized + lazy, fonts preloaded — enforced as a gate in `ux-verify` | `ux-verify` |
| Observability (prod) | **error tracking** (Sentry) + structured logs + RUM; **SLOs** with alerts on error-rate/latency; a **documented rollback**; a feature isn't shipped until it can be watched and reverted | `app-observability` |
| Usability | Nielsen heuristics; recognition over recall; undo over confirm; onboarding via empty states | `ux-usability` |
| Content / admin | add a CMS only when non-devs edit content; Laravel→Filament/Statamic, Next→Payload, legacy/PostGIS→Directus | `app-cms` |
| Cross-cutting concerns | encryption (TLS/argon2/at-rest), **idempotency keys on every state-change**, validation, audit logging, secrets never in repo, rate-limit + queue for throughput — non-negotiable | `app-security`, `app-data`, `app-guardrails`, `app-spec-kit` |
| Complex / client feature | run **SDD**: a constitution (guardrails) + spec first, then plan→tasks→implement; quality gate before done | `app-spec-kit` |
| Default stacks (you own) | React/Next+TS (+Zod), FastAPI (+Pydantic/SQLModel), or Laravel (+Eloquent); Postgres/PostGIS; Tailwind + the signature preset (CSS-first on Tailwind v4 — see the preset header) | — |
| Platform builds (you don't own the stack) | WordPress → a signature plugin/child theme via theme.json (the Arthaus pattern); Shopify/Webflow/Ghost/Framer → full signature; Squarespace/Wix → partial via injected tokens | `platform-wordpress`, `platform-adapters` |

## Philosophy (why the defaults are what they are)
1. Decide once, reuse everywhere — if you can't name it, it's a guess.
2. Default to restraint — one accent, two weights, borders over shadows, short motion.
3. Content is the hero; chrome stays quiet.
4. States are the design — idle, hover, focus, busy, success, error, empty, disabled, offline.
5. Invisible when right; loud when wrong.
6. The AI-made tell is decoration with nothing to show — swap it for the real thing.
7. Everything deliberate — if someone points at any pixel, you can say why.

## Accessibility (never optional)
Contrast 4.5:1 body / 3:1 large / 3:1 focus ring; never color alone (color + icon/label); visible
focus always, focus ring ≠ active color; logical tab order; ARIA live regions for async;
`inputmode`/`autocomplete` on inputs; ≥44px touch targets.

## De-AI tells to kill
> The deep version — the 12 animation principles applied to UI, the de-slop technique library
> (film grain, tinted neutrals, closure, labor illusion, origin-aware popups, layout stability…),
> and the full unslop checklist — is **`ux-craft`**. Load it for a polish pass or whenever a screen
> "looks AI."

**Dashboard:** purposeless gradients · colorful KPI icon tiles · flat 4-equal-card hierarchy ·
everything floating · filler copy. → flat accent · number is hero · one primary + three secondary ·
borders + nested radii · labels with a reference + a sparkline.
**Landing hero:** gradient adjective headline · purple blob · two equal buttons · fake social
proof · three icon-circle cards. → outcome + audience · neutral bg · one primary + a text link ·
one real quote · one screenshot + three annotations.

## Justify with a law, not taste
Fitts, Hick, Miller, Jakob, Doherty (400ms), Aesthetic-Usability, Von Restorff, Serial Position,
Peak-End, Zeigarnik, Tesler, Postel, Gestalt Proximity.

## Master audit checklist
- [ ] One accent; status = grey icons; red ≤1–2
- [ ] Light default: white canvas / near-black text (dark mode: near-black canvas / off-white text); never #000/#FFF; emphasis via opacity
- [ ] UI 13px / rows 32px / −0.01em / 400·600; body ≥16px; line ~70; ≤2 typefaces; tabular right-aligned numbers
- [ ] 4px grid; 16px icons; outer ≥ inner padding; button H≈2×V; primary ≈2× body
- [ ] Depth = soft shadow (light) / surface value + 1px border (dark); nested radius = outer − gap
- [ ] One primary + three secondary; everything aligned; no two hard divides adjacent
- [ ] Contrast 4.5/3/3; never color alone; visible focus ≠ active color; ≥44px targets
- [ ] Motion: <100ms feedback, ~150ms transitions, faster exits, no overshoot, reduced-motion
- [ ] <640px: tables→cards, bottom tabs, bottom sheets with snap points
- [ ] None of the dashboard or landing AI tells

This is the **visual** audit. For a specific component, load its ux-* skill and run that checklist
too. For the engineering + runtime gates, run **`app-check`** (validation + guardrails + security),
**`ux-verify`** (a11y + the performance budget), and wire **`app-observability`** (monitoring +
tested rollback) before calling it shipped. Then Verify, then Serve.
