# MAINTENANCE — keeping ux-system fresh

The rules and tokens are stable (px, ms, ratios, OWASP categories, Nielsen heuristics don't rot).
What can drift over time is the **tooling, licenses, and library names** the skills point at.
Re-check these a couple of times a year, or when a project hits one.

## Things that can go stale (and where)
| Item | Skill / file | Watch for |
|---|---|---|
| **Tailwind config model** | `ux-foundations/assets/tailwind.preset.js` | v4 is CSS-first (`@theme`/`@source`); the JS preset works via `@config`. `signature.css` (plain CSS vars) is version-proof. If v5 changes again, prefer the CSS-var path. |
| **Remotion license** | `ux-showcase` | "free for individuals/small companies, bigger pay" — thresholds can change; check remotion.dev/license before a commercial build. |
| **Hyperframes license** | `ux-showcase` | open-source but confirm the exact license on its repo before shipping commercial. |
| **Map tiles / libraries** | `ux-maps` | OpenFreeMap is a free hosted service (could change terms) — self-host Protomaps for production. MapLibre/Leaflet open; Mapbox GL v2+ stays proprietary. |
| **axe-core / Playwright APIs** | `ux-verify/assets/verify.mjs` | stable, but if `@axe-core/playwright` changes its export, adjust the `AxeBuilder` import. Pin versions in the project, not here. |
| **CMS products & versions** | `app-cms` | Payload/Strapi/Directus/Filament/Statamic evolve fast; the *decision logic* holds, verify the current version/features when you pick one. |
| **OWASP Top 10** | `app-security` | **mapped to the 2025 edition** (as of the v3.14 audit). Revised roughly every few years — re-map the table when the next edition lands (watch ~2028). |
| **Font availability** | `signature.css` | Inter / Geist Mono are placeholders; confirm the chosen fonts still load / are licensed. |
| **Style trends** | `ux-style-directions` | morphisms and trends come and go; add/retire looks as needed — the delta-over-signature method stays. |
| **WordPress theme.json** | `platform-wordpress/assets/theme.json` | schema is `version: 3` (WP 6.6+); if WP bumps the theme.json version or changes `settings.custom` variable naming, update the asset. Block themes are current; classic-theme path is the fallback. |
| **Hosted platform extension points** | `platform-adapters` | Shopify/Webflow/Squarespace/Wix/Framer change their custom-code and variable features often; verify the current injection point when you take a project on. |
| **Core Web Vitals thresholds** | `ux-foundations`, `ux-verify/assets/perf.mjs` | Google revises the vitals and their "good" thresholds (FID→INP happened in 2024). Re-check the current metric set + budgets; `INP < 200ms` is field-only (TBT is the lab proxy in perf.mjs). |
| **PWA tooling** | `ux-offline` | Workbox / `vite-plugin-pwa` / `next-pwa` evolve; the cache-strategy *decisions* hold, verify the current plugin/API when you wire a service worker. `idb` for IndexedDB is stable. |
| **Realtime libs** | `ux-realtime` | Laravel Reverb/Echo, Pusher, native WS APIs shift; the poll→SSE→WS decision holds. SSE (`EventSource`) + `Last-Event-ID` are web standards and stable. |
| **Observability vendors** | `app-observability` | Sentry SDK names/quotas and OpenTelemetry instrumentation packages change; `web-vitals` is stable. The signals (logs/metrics/traces + RUM + SLO + rollback) don't rot. |
| **Forms standards** | `ux-forms` | Cites WCAG 2.2, NIST SP 800-63B-4 (final, Jul 2025: 15-char minimum single-factor, no composition rules, breached-list check) and the APG date-picker keys. Re-check when WCAG 3 or the next 800-63 revision lands. `appearance: base-select` is Chromium-only as of late 2026; drop the "where supported" caveat once other engines ship it. |

## Fixed in the v3.3.1 audit (for the record)
- **Fonts weren't loaded** — `signature.css`/`theme.json` named Inter/Geist Mono but nothing imported them. Fixed: `signature.css` now has a fonts note with two load options; `platform-wordpress` notes the WP Font Library path. Set a `<link>`/self-host (preferred) or uncomment the `@import`.
- **axe import fragility** — `verify.mjs` now resolves `AxeBuilder` from a named *or* default export, so it won't break across `@axe-core/playwright` versions.

## Fixed in the v3.3.2 dry run (caught by actually running verify)
- **verify.mjs used `browser.newPage()`** — axe-core/playwright requires a page from an explicit `browser.newContext()`, so the a11y pass threw on every run. Fixed to create a context per breakpoint and close it after. Confirmed working end-to-end against a live page (3 breakpoints + axe, exit 0 on a clean page; correctly flagged a real contrast failure on a bad one).
- **Note for users:** `verify.mjs` imports `playwright` as an ESM package, so Playwright must be a **local** dev dependency (`npm i -D playwright @axe-core/playwright`) — a global-only install won't resolve for ESM. The skill already says to install it locally.

## Signature identity (set in v3.4 — no longer a placeholder)
- **Name:** The Walking Paradox (**TWP**); token prefix `--twp-`.
- **Mode:** light-first (white canvas, near-black text); dark mode is the override via `data-theme="dark"`.
- **Accent:** blue `#2563EB` (light) / `#3B82F6` (dark) — **swappable per project**: change `--twp-accent` only; black/white/neutrals stay constant, so the system still reads as yours. Mirror any accent change in `twp-map-style.json` and `platform-wordpress/assets/theme.json` if those are used.
- **Stacks** in `DESIGN.md` are per-project; fill them in at `/ux-new`.

## Added in v3.13 (full-stack coverage — from the system-design map)
Mapping the 180 frontend concepts against the system exposed six runtime gaps; all were added as
**additive** decisions (nothing existing changed behavior):
- **Rendering strategy** + **client-state** decisions → new rows in `ux-foundations` (per-route SSG/SSR/ISR/CSR/RSC; TanStack Query for server state + Zustand for UI state).
- **Performance budget** → `ux-verify/assets/perf.mjs`, a *separate* gate that reuses the same Playwright (no new dependency, a11y pass untouched). Gates LCP<2.5s / CLS<0.1 / TBT<200ms; JS size is advisory. **Dry-run verified**: clean page exits 0, blown CLS (0.555) prints OVER and exits 1. INP is field-only → validated in prod, not the lab.
- **ux-offline** (PWA/caching), **ux-realtime** (poll/SSE/WS), **app-observability** (error tracking, RUM, SLOs, tested rollback) → three new skills.
- Constitution gained **Article XI — Observable & reversible** and a performance line in Article X.
- Skill count 28 → 31; `/ux-perf` command added. The companion `SYSTEM-DESIGN-MAP.md` (repo root) documents the coverage and the backend decks that round it to full-stack.

## Fixed in the v3.14 audit (full skill audit — staleness + gaps)
Audited all 31 skills, 13 commands, 6 agents, and every asset. Integrity was clean (all
frontmatter valid, no dangling skill refs, no missing assets — `av-production` correctly points at
`ux-showcase/assets/*`). Real findings fixed:
- **OWASP Top 10 was the 2021 list** — `app-security` is now mapped to the **2025 edition** (web-verified at owasp.org/Top10/2025): Security Misconfiguration → #2, **Software Supply Chain Failures** is the expanded #3, SSRF folded into A01, and a new **A10 Mishandling of Exceptional Conditions** (now owned by `app-guardrails`). Checklist + cross-links updated.
- **Dangling reference from v3.13** — `app-observability` told you to put the rollback runbook "in DESIGN.md," but the template had no such section. Added a **Runtime & operations** block + rollback runbook to `DESIGN.template.md` capturing the v3.13 decisions (rendering, state, realtime, offline, perf budget, error tracking, SLOs).
- **ux-serve didn't carry observability** — the Serve lifecycle step says wire monitoring + rollback, but `ux-serve` ended at deploy. Added a "watchable + revertible" step and checklist item.
- **Overlap guard** — `app-guardrails`' Observability row now points to `app-observability` (the dedicated prod-watch skill) so the two don't fight for the same trigger.

### v3.14.1 fine-tune (triggering + consistency, no behavior change)
- Description-collision pass over all 31 skills: no critical overlaps (motion family and the validation/forms pair are cleanly scoped). Soft overlaps cross-linked so the right dedicated skill fires: `ux-feedback` now points to `ux-realtime` (live reconcile) and `ux-offline` (durable queue/PWA); `app-guardrails` pairs to `ux-offline` + `app-observability`.
- The `ux-foundations` **master audit** was design-only; its closing now routes to the engineering + runtime gates (`app-check`, `ux-verify` perf, `app-observability`), so `/ux-audit` is complete.
- `DESIGN.template.md` style-direction list aligned with the full `ux-style-directions` set (added neo-brutalist + the morphisms).

### Noted, not changed (watch when you next touch them)
- `code-review/assets/code-review.yml` pins `anthropics/claude-code-action@v1` — it carries its own "verify the current version" note; confirm the action name/inputs when you wire CI.
- Fonts (Inter/Geist Mono), Tailwind v4 path, MapLibre/OpenFreeMap, WP theme.json v3 — all still current per their rows above.

## v3.27.1 (ux-forms review — fixes + researched staleness pass)
- **Wrong figure:** "border-only red fails ~12% of users" → about 1 in 12 men and 1 in 200 women (MedlinePlus/NEI).
- **Added accessible error wiring:** `for`/`id`, `aria-describedby` (error id only while shown), `aria-invalid`, required marked in text, error summary or first-field focus on failed submit, submit as the backstop to blur, server always validates, submit stays enabled. Plus `type`/`autocomplete` on every field (WCAG 1.3.5) and no repeated entry (3.3.7).
- **Password was stale:** composition checklist + "entropy" meter → NIST SP 800-63B-4 (Jul 2025): length minimum (15 single-factor / 8 with MFA), ≥64 allowed, no composition rules, breached-list check, paste + managers allowed, `new-password`/`current-password`, no hints or forced rotation.
- **OTP:** prefer one input (Chrome guidance), strip non-digits only for numeric codes, never `type="number"`, WebOTP SMS line, server rate-limits attempts (NIST); cut the unbacked "avoids 429 bans".
- **Date picker:** known dates are typed (GOV.UK); presets only for range filters; cut the unbacked "≈90% of cases"; keyboard aligned to the APG example (Home/End, Shift+PageDown, Esc returns focus).
- **File upload:** a real Choose-file button alongside the dropzone (WCAG 2.5.7), type/size checked before upload.
- **States:** loading no longer "blocks input" (async checks never block typing; double-submit is handled at the button + server); disabled discouraged; focus ring cites 1.4.11/2.4.11/2.4.13. Select starts from native `<select>` (`appearance: base-select`). Reduced motion covers every animation.
- `ux-foundations` Validation row updated to match.

## v3.17.1 (capcut-handoff → full event-edit builder)
- Made `capcut-handoff` the **primary CapCut skill** (the user edits mostly in CapCut). New `capcut_build.py` builds a full draft from a JSON spec (`edit.example.json`): beat-synced cuts, per-clip trim + slow-mo, transitions, clip intros, Ken Burns keyframes, a music track with fades, OBB/CBB + subs with text animations, lower-thirds, and SRT captions, on separate tracks, reel or landscape.
- **Validated in the workspace:** every feature builds valid CapCut draft JSON (tested with a full spec → 3 video + 1 audio + 7 text segments, 3 animations, 2 Ken Burns keyframe segments). Caught + fixed two real bugs (source range overrunning clip/song length).
- Effect names are **CapCut-version-specific** (many non-English) — `capcut_build.py --list` prints the valid transition/intro/outro/filter names for the installed version, and the builder skips unknown names gracefully so a spec never crashes. `capcut_draft.py` stays as the quick flag-based lay-down.

## Added in v3.17 (event-video editing — resolve-editor + capcut-handoff)
- Two new skills for **real event footage** (weddings, birthdays, cinematic, reels), distinct from `av-editor` (which is UI/motion-graphics): the creative cut stays the human's; Claude does the tedious 60%.
  - **`resolve-editor`** — Claude drives **DaVinci Resolve** via its Python scripting API: ingest/organize, beat-sync markers (cut-to-music), rough assembly, OBB/CBB, captions, reframe, render. The pro backbone (Resolve is free, cinematic-grade, and the only major NLE Claude can script).
  - **`capcut-handoff`** — CapCut can't be driven live, so this preps + lays down a CapCut **draft** (clips + OBB/CBB) you finish by hand, via the unofficial `pycapcut` draft writer.
- **Validated in the workspace:** `beat_markers.py` (librosa, tested on a known 120 BPM track → correct tempo + beat frames) and `capcut_draft.py` (tested → valid CapCut drafts, horizontal + vertical, non-overlapping OBB/CBB). The Resolve drive-scripts (`resolve_ingest/markers/render.py`) are accurate to the DaVinciResolveScript API but **can't be dry-run without Resolve** — refine live on the Mac.
- Wired: `/resolve-editor` + `/capcut-handoff` commands; cross-links from `av-editor`. Skills 33 → 35.
- **Watch items:** DaVinci Resolve scripting API (stable across v18/19/20, but confirm env paths per OS; a Resolve MCP server is an alternative for live control). `pycapcut` writes CapCut's **unofficial** draft schema — version-fragile; keep it in step with the installed CapCut. `librosa` is heavy; `aubio` is the lighter beat-detection alternative (both supported in `beat_markers.py`).

## Added in v3.16 (av-editor — editable, layered video)
- New skill **`av-editor`**: video as an editable **Remotion project** + **Remotion Studio** on localhost (timeline, live preview, props panel) — the "actual video editor" answer. Features: opening/closing **billboards**, kinetic typography, **motion tracking**, **background removal/matting** (`@remotion/video-matting`, first-party), transitions, animated captions, audio-reactive, render presets (16:9 / 9:16 reel / 1:1).
- Ships a **verified** signature starter in `assets/scaffold/` (React/TS Remotion project) — `tsc --noEmit` passes and it **render-tested** to a real 1920×1080 H.264 MP4 in the container (only the Google-Font fetch needs network, which is fine on a normal machine). Plus `assets/motion-track.py` (OpenCV CSRT → `track.json`, tested on OpenCV 5) and `scripts/matte.mjs` (video-matting template).
- Wired: `/av-editor` command; cross-links from `av-production` and `ux-showcase`; Remotion license caveat carried over (free for individuals/small companies, bigger companies pay). Skills 32 → 33.
- **Watch items:** Remotion (~v4.0.5xx) and especially `@remotion/video-matting` (brand-new) move fast — confirm package/API names on upgrade. Tracking: CoTracker3 is current SOTA for hard tracks; CSRT is the no-GPU fallback. The scaffold pins `4.0.489` across `@remotion/*`; bump together via `npm run upgrade`.

## v3.15.1–.2 (ux-craft catalogs, verified)
- Folded the full source lists into `ux-craft` as reference catalogs: the 20 design terms, the 20-step unslop checklist, 20 beautiful-animation moves, the 22-background catalog, and a *dates-fast* AI-trends catalog. All items were read directly from the reels (browser pane + progress-bar seek to beat the login wall) and verified — no placeholder guesses remain.

## v3.15.3 audit (doc-sync)
- Full re-audit: structure clean (32 skills / 14 commands / 6 agents, all frontmatter valid, no dangling refs, no missing assets), no new staleness (OWASP already on 2025; only version pins are `claude-code-action@v1` + `checkout@v4`, both fine with the existing note). Fixed doc-sync gaps: `/ux-craft` and `/review` were missing from the README command line and `ux-craft` from the manifest description — added.

## Added in v3.15 (ux-craft — from the Charles Liu reels)
- New skill **`ux-craft`**: the deep version of ux-foundations' "de-AI tells" — the 12 Disney animation principles applied to UI motion, a named de-slop technique library (film grain, tinted neutrals, closure, continuity, labor illusion, origin-aware popups, layout stability, optimistic updates, materiality, anthropomorphism, recognition-over-recall), a typography/terms glossary, and an unslop checklist. Synthesized from Charles Liu's design-engineering reels (which credit Disney's *Illusion of Life*, Jon Yablonski's *Laws of UX*, Raphael Salaja's userinterface.wiki, Emil Kowalski). `ux-foundations` cross-links it from the de-AI tells section and the build step; `/ux-craft` command added. Skills 31 → 32.
- **Watch item:** the "AI slop" framing and trend catalog (dithering, fluted glass, thermal gradients, etc.) are fashion-dated — the *principles* (animation laws, Laws of UX, typographic terms) don't rot, but refresh the trend/texture examples as looks change. userinterface.wiki and lawsofux.com are the durable sources.

## Design guards against future problems
- **Skill triggering:** with 20+ skills, descriptions are written to not overlap (e.g. ux-web-motion vs ux-motion-reel vs ux-showcase; app-validation vs ux-forms). If a wrong skill starts firing, tighten the `description`, don't duplicate content.
- **No pinned versions in skills:** skills name tools, not versions, so they don't rot; pin versions in each *project* instead.
- **CSS variables over framework lock-in:** `signature.css` is plain CSS, so it survives framework/Tailwind churn. Keep it the source of truth; the Tailwind preset just mirrors it.
- **Rules cite a source or a number**, so they're checkable, not fashion — that's what keeps the system from going stale as opinion.

## How to update
Edit the skill's SKILL.md (and bump `version` in `.claude-plugin/plugin.json`). Re-zip the folder.
Nothing here depends on an external build — it's Markdown + a little CSS/JS.
