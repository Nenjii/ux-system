# DESIGN.md — <project name>

The signature contract for this project. Claude reads this at the start of every
session and every screen is built from it. Fill the Design Read once; it rarely changes.

## Design Read (one line)
> What this is, who it's for, and the one feeling it should give.
> e.g. "Admin console for clinic staff — fast, dense, trustworthy, nobody's first job."

## Dials (set once, 1–5)
- **Variance** (how far from the signature default): `2`  — 1 = strict signature, 5 = expressive
- **Motion** (how much animation): `2`           — 1 = near-still, 5 = lively
- **Density** (how packed): `4`                  — 1 = airy/marketing, 5 = pro-tool dense

## Signature
- Base theme: **TWP** (twp/signature.css + twp/tailwind.preset.js). Light default.
- Style direction: `default`  — or any from `ux-style-directions`: minimalist · editorial · high-end/luxe · brutalist · neo-brutalist · playful · technical · a morphism (glass/neumorphism/clay/aurora/skeuomorphic/flat/bento)
- Token overrides (only what differs from the signature):
  - `--twp-accent:` <hex, if this client needs its own>
  - `--twp-font-ui:` <if not Inter>
- Type pairing: UI = <font>, Display = <font or same>, Mono = <font>

## Locked decisions (the algorithm already chose — don't re-research)
Record only project-specific exceptions; the defaults live in ux-foundations §Algorithm.
| Fork | Choice |
|---|---|
| Nav | desktop sidebar + mobile bottom tabs |
| Primary CTA per view | exactly one |
| Destructive confirm | undo + 10s countdown (modal only if irreversible) |
| … | … |

## Stack
- Build type: <own-stack app / platform build>
- Framework or platform: <Next / Vite+React / Laravel Blade / static HTML  —or—  WordPress / Shopify / Webflow / Ghost / Framer / Squarespace / Wix>
- Components: <shadcn+Radix / hand-built from twp tokens / WP blocks+patterns / platform-native>
- Signature delivery (platform builds): <WP signature plugin + child theme / Liquid theme / Webflow custom code + variables / platform custom CSS>
- Deploy / install: <Vercel / Netlify / static host / VPS  —or—  theme-or-plugin zip installed on the platform>

## Runtime & operations (the v3.13 decisions — record the choice per project)
Defaults live in ux-foundations §Algorithm; note only what this project picks.
| Fork | Choice for this project |
|---|---|
| Rendering strategy (per route) | <SSG / SSR / ISR / CSR / RSC — e.g. marketing=SSG, app=CSR> |
| Client state | server=TanStack Query · UI=<Zustand / Context> |
| Realtime (if any) | <none / polling / SSE / WebSocket>  → `ux-realtime` |
| Offline / PWA | <no / yes: app-shell + offline queue>  → `ux-offline` |
| Performance budget | LCP<2.5s · CLS<0.1 · TBT<200ms · JS≤170KB (override only with a reason) → `ux-verify` `perf.mjs` |
| Error tracking | <Sentry DSN / GlitchTip / none-yet>  → `app-observability` |
| SLOs | <e.g. 99.9% up · p95 API <400ms · error <1%> |

### Rollback runbook (filled from app-observability)
- Revert command: `<platform redeploy of previous SHA / git revert + deploy>`
- Verify-after: `<health check + smoke test URL>`
- Migrations: backward-compatible (expand → migrate → contract) so code can revert without data loss.

## Decisions log (append as you make calls)
- <date> — chose X over Y because …
