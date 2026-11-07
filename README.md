# ux-system — your signature system for building secure, usable apps

Not a pile of rules to read each time, and not only a look. This is **one signature** — yours —
delivered as real code plus an **algorithm**: at every fork (design *and* engineering) the choice
is already made, so you stop researching "the best X" and just build. It runs the whole lifecycle:

> **Design Read → Blueprint → Tokens → Build → Harden → Verify → Serve → Showcase**

Two tiers: a **UI tier** (how it looks and feels) and an **engineering tier** (validation, data,
errors, security) — because your apps should be usable *and* hard to break. It also carries your
signature onto **platforms you don't own the stack of** (WordPress, Shopify, Webflow, …), the way
a custom plugin/theme does. Every project starts from a `DESIGN.md` contract and the signature
theme, so everything you ship is consistent, secure by default, and recognizably yours.

Synthesized from the free breakdowns at designmotionhq.com/patterns, Anthony Hobday's "safe rules,"
and Jon Yablonski's Laws of UX — then made into code and a workflow. Independent; not affiliated.

## The signature, as code
In `skills/ux-foundations/assets/`:
- **`signature.css`** — the theme as CSS variables (`--twp-*`). Light default + light override. Works in React, Laravel/Blade, or static HTML.
- **`tailwind.preset.js`** — the same tokens as Tailwind utilities (`bg-canvas`, `rounded-card`, `text-ink-2`).
- **`DESIGN.template.md`** — the per-project contract (Design Read, dials, locked decisions, stack, log).

Rename the `--twp-` prefix and retune the values in one place to make the signature fully your own.

## Skills (trigger by task)

**UI tier**
| Skill | Fires on |
|---|---|
| **ux-foundations** | the hub — signature tokens, the locked decision algorithm (design + engineering), the lifecycle, the master audit. Load first. |
| **ux-blueprint** | the skeletal block map before building — site map, labeled page skeletons, per-block content intake, a grey-box wireframe for client sign-off. |
| **ux-components** | base kit — buttons, nav, cards, badges, avatars, breadcrumbs, pagination, accordions, icons. |
| **ux-usability** | user-friendliness — Nielsen heuristics, onboarding, error recovery, keyboard, i18n. |
| **ux-style-directions** | a different feel as token deltas: minimalist · editorial · high-end/luxe · brutalist · neo-brutalist · playful · technical · the morphisms (glass · neumorphism · clay · aurora · skeuomorphic · flat/material · bento). |
| **ux-data-table** | tables, bulk actions, selection, filter chips, search. |
| **ux-forms** | forms, field states, validation UX, date/OTP/file/password/dropdown. |
| **ux-overlays** | modals, bottom sheets, tooltips, command palette, tabs. |
| **ux-feedback** | loading, skeletons, optimistic UI, autosave, toasts, undo, destructive actions. |
| **ux-landing-page** | hero, the 5-section skeleton, cards, de-AI tells, microcopy. |
| **ux-portfolio** | portfolio sites — work-as-hero, selected-work grid, case-study pages, hire-me CTA, image perf (ships a case-study/intake template). |
| **ux-maps** | maps & GeoJSON — markers, clusters, choropleth, geotag picker (ships a MapLibre dark style). |
| **ux-web-motion** | page motion in the signature (restrained) — scroll reveals, hero/section entrances, route transitions. |
| **ux-web-motion-expressive** | bold page motion for client/marketing sites — animated backgrounds, parallax, scroll-scrubbed, WebGL/3D. |
| **ux-motion-reel** | a 9:16 pattern explainer (teach a UX concept). |
| **ux-showcase** | promote a finished product — reel + hackathon pitch (Hyperframes/Remotion/ffmpeg). |
| **av-production** | the audio+video toolchain — yt-dlp sourcing, capture, ffmpeg edit/encode, audio cleanup, Whisper captions (ships captions.sh). |

**Engineering tier**
| Skill | Fires on |
|---|---|
| **app-validation** | input/data validation — one schema, client for UX + server for trust, allowlist, sanitize/encode. |
| **app-data** | database — schema, migrations, indexing, safe queries, transactions, soft-delete, PostGIS. |
| **app-guardrails** | errors, edge cases, failure modes — boundaries, retries, idempotency, graceful degradation. |
| **app-security** | secure by default (OWASP) — authz, injection/XSS/CSRF, secrets, headers, uploads, privacy. |
| **app-cms** | content management — whether you need one, headless vs native, modeling, roles, draft/publish, media. |
| **app-spec-kit** | Spec-Driven Development + guardrails — a constitution (encryption, idempotency, audit, secrets, throughput) + spec→plan→tasks→implement, for complex/client features. |

**Platform builds (you don't own the stack)**
| Skill | Fires on |
|---|---|
| **platform-wordpress** | WordPress — a signature plugin/child theme via theme.json, block styles, patterns, WP security + packaging (ships a theme.json). |
| **platform-adapters** | Shopify · Webflow · Squarespace · Wix · Ghost · Framer · Bubble — inject the signature through each platform's extension point, with its ceiling. |

**Verify & ship**
| Skill | Fires on |
|---|---|
| **ux-verify** | render at breakpoints + axe-core a11y + signature eye-checks (ships `verify.mjs`). |
| **ux-serve** | detect the stack, build, preview, deploy to the DESIGN.md target. |

## Commands
`/ux-new` (scaffold DESIGN.md + tokens) · `/ux-blueprint` · `/ux-audit` · `/ux-restyle` · `/spec-new` (SDD) · `/app-check` (harden: validation + guardrails + security) · `/ux-verify` · `/ux-ship` · `/ux-showcase` · `/av-captions` · `/av-produce`.

## Agents & the token strategy
Match the model to the task and keep noisy work out of the main thread. Each agent runs in its own
context, so its screenshots, grep dumps, and search results **don't** cost main-thread tokens —
only its short report returns. Delegate with the Task/Agent tool.

| Agent | Model | Delegate when | Why it saves tokens |
|---|---|---|---|
| **twp-architect** | opus | a complex/client feature needs real planning — blueprint, spec, constitution, tasks | hard reasoning, done once, up front |
| **twp-builder** | sonnet | implementing a screen/component/feature from the locked decisions | the workhorse; the bulk of the work |
| **twp-verifier** | sonnet (haiku-able) | checking a build — render + axe + signature eye-checks | screenshots + axe output stay in its context |
| **twp-security-auditor** | opus | a security / `app-check` pass over a repo | many greps stay isolated; only findings return |
| **twp-researcher** | sonnet (haiku-able) | any fan-out search or "what's the best X right now" | search/page dumps stay out of the main thread |

Rule of thumb: **Haiku** for mechanical/high-volume (run-and-summarize, single-fact lookup),
**Sonnet** for building and most review, **Opus** only for architecture and deep security reasoning.
The main thread orchestrates and stays lean; the subagents do the heavy, noisy work.

## A typical run
```
/ux-new a dashboard for clinic staff        → writes DESIGN.md, drops in the signature
"build the issues table and a settings form" → loads ux-data-table + ux-forms, builds from tokens
/ux-verify http://localhost:3000            → screenshots at 3 widths + a11y pass + eye-checks
/ux-ship                                     → build, preview, deploy to the DESIGN.md target
```

## Install
- **Claude Code:** `/plugin` → add from local path → point at this `ux-system` folder. Skills trigger by task; commands appear as `/ux-*`.
- **Other SKILL.md agents (Cursor/Codex/OpenCode):** copy `skills/<name>/` into the agent's skills dir.
- **Verify needs** (once per project): `npm i -D playwright @axe-core/playwright && npx playwright install chromium`.

## Pair with
**shadcn-ui/ui** (MIT) or **radix-ui/primitives** (MIT) for component *code* — style them to the
signature tokens. These skills supply the decisions and the theme.

## Credit / license
Independent descriptions. Laws of UX (lawsofux.com) is CC BY-NC-ND — the named laws are referenced,
its prose is not reproduced.
