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
| **OWASP Top 10** | `app-security` | revised roughly every few years — re-map the table when a new edition lands. |
| **Font availability** | `signature.css` | Inter / Geist Mono are placeholders; confirm the chosen fonts still load / are licensed. |
| **Style trends** | `ux-style-directions` | morphisms and trends come and go; add/retire looks as needed — the delta-over-signature method stays. |
| **WordPress theme.json** | `platform-wordpress/assets/theme.json` | schema is `version: 3` (WP 6.6+); if WP bumps the theme.json version or changes `settings.custom` variable naming, update the asset. Block themes are current; classic-theme path is the fallback. |
| **Hosted platform extension points** | `platform-adapters` | Shopify/Webflow/Squarespace/Wix/Framer change their custom-code and variable features often; verify the current injection point when you take a project on. |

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

## Design guards against future problems
- **Skill triggering:** with 20+ skills, descriptions are written to not overlap (e.g. ux-web-motion vs ux-motion-reel vs ux-showcase; app-validation vs ux-forms). If a wrong skill starts firing, tighten the `description`, don't duplicate content.
- **No pinned versions in skills:** skills name tools, not versions, so they don't rot; pin versions in each *project* instead.
- **CSS variables over framework lock-in:** `signature.css` is plain CSS, so it survives framework/Tailwind churn. Keep it the source of truth; the Tailwind preset just mirrors it.
- **Rules cite a source or a number**, so they're checkable, not fashion — that's what keeps the system from going stale as opinion.

## How to update
Edit the skill's SKILL.md (and bump `version` in `.claude-plugin/plugin.json`). Re-zip the folder.
Nothing here depends on an external build — it's Markdown + a little CSS/JS.
