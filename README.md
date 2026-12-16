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
| **ux-craft** | remove AI-slop tells, add human craft — the 12 animation principles applied to UI, a de-slop technique library (film grain, tinted neutrals, closure, labor illusion, origin-aware popups, optimistic updates…), and an unslop checklist. The deep version of de-AI tells. |
| **ux-data-table** | tables, bulk actions, selection, filter chips, search. |
| **ux-forms** | forms, field states, validation UX, date/OTP/file/password/dropdown. |
| **ux-overlays** | modals, bottom sheets, tooltips, command palette, tabs. |
| **ux-feedback** | loading, skeletons, optimistic UI, autosave, toasts, undo, destructive actions. |
| **ux-landing-page** | hero, the 5-section skeleton, cards, de-AI tells, microcopy. |
| **ux-portfolio** | portfolio sites — work-as-hero, selected-work grid, case-study pages, hire-me CTA, image perf (ships a case-study/intake template). |
| **ux-maps** | maps & GeoJSON — markers, clusters, choropleth, geotag picker (ships a MapLibre dark style). |
| **ux-realtime** | live data — polling vs SSE vs WebSocket, reconnect/backoff, optimistic + reconcile, presence. |
| **ux-offline** | PWA & caching — service worker, app-shell/cache strategies, offline write queue + sync, install. |
| **ux-web-motion** | page motion in the signature (restrained) — scroll reveals, hero/section entrances, route transitions. |
| **ux-web-motion-expressive** | bold page motion for client/marketing sites — animated backgrounds, parallax, scroll-scrubbed, WebGL/3D. |
| **ux-motion-reel** | a 9:16 pattern explainer (teach a UX concept). |
| **ux-showcase** | promote a finished product — reel + hackathon pitch (Hyperframes/Remotion/ffmpeg). |
| **av-editor** | an actual video editor on localhost — video as an editable Remotion project (timeline, layers, live preview). Opening/closing billboards, kinetic typography, motion tracking, background removal/matting, transitions, animated captions, audio-reactive. Ships a signature starter. |
| **av-production** | the audio+video toolchain — yt-dlp sourcing, capture, ffmpeg edit/encode, audio cleanup, and a 3-lane transcriber: **Parakeet** (fast English, Apple Silicon), **Whisper** (Taglish/multilingual), **WhisperX** (word-pop captions + speaker diarization) — ships `captions.sh`. |
| **resolve-editor** | Claude-assisted editing of **real event footage** (weddings, birthdays, cinematic, reels) in DaVinci Resolve — ingest, beat-sync markers (cut-to-music), rough assembly, OBB/CBB, captions, reframe, render. You make the creative cut; Claude drives the tedious 60% via Resolve's API. Ships a tested beat-marker tool + `music_energy.py` (downbeats + energy peaks → speed-ramp/impact points). |
| **capcut-handoff** | prep + draft hand-off to CapCut for fast mobile/social finishing — organizes clips, captions, OBB/CBB titles, and lays down a CapCut draft (clips + billboards) you open and finish by hand. Ships a tested draft builder. |
| **reanimate** | reverse-engineer an animation from almost any file type into an editable motion spec — recovers duration/fps/cuts + per-scene camera/subject motion from video/GIF, or parses Lottie/SVG/CSS directly. Rebuilds into Remotion, **Blender 3D**, CSS, Lottie, or a CapCut draft; ships bridge scripts to Blender and Remotion + a tested `reanimate.py`. |
| **cinetic** | the signature **cinematic event look** (cine + kinetic) applied consistently across Resolve, CapCut, and Remotion — 2.39 letterbox, restrained teal-orange grade, grain, 24fps feel; cuts on downbeats, speed ramps on energy peaks, slow-mo on emotional beats; music-led audio; signature OBB/CBB. Ships `cinetic.json` (preset) + a tested `cinetic_grade.sh` (ffmpeg quick-look). |
| **meeting-notes** | structured notes from a **Meet / Zoom / Teams** meeting **without** the platform captions — captures the meeting audio at the OS level, transcribes it via `captions.sh` (WhisperX diarization for who-said-what), and turns the transcript into TL;DR / decisions / action items / timeline. Works for any meeting app (records audio, not captions). Ships `record_meeting.sh` + a tested `notes_from_transcript.py`. Consent-first. |

**Engineering tier**
| Skill | Fires on |
|---|---|
| **app-validation** | input/data validation — one schema, client for UX + server for trust, allowlist, sanitize/encode. |
| **app-data** | database — schema, migrations, indexing, safe queries, transactions, soft-delete, PostGIS. |
| **app-guardrails** | errors, edge cases, failure modes — boundaries, retries, idempotency, graceful degradation. |
| **app-security** | secure by default (OWASP) — authz, injection/XSS/CSRF, secrets, headers, uploads, privacy. |
| **app-cms** | content management — whether you need one, headless vs native, modeling, roles, draft/publish, media. |
| **code-review** | AI PR/diff review (CodeRabbit-style) against your constitution + signature; ships a GitHub Action. |
| **app-spec-kit** | Spec-Driven Development + guardrails — a constitution (encryption, idempotency, audit, secrets, throughput) + spec→plan→tasks→implement, for complex/client features. |
| **app-observability** | production watch — error tracking (Sentry), structured logs, RUM (real LCP/INP/CLS), SLOs + alerts, a tested rollback. Closes the loop with ux-verify. |

**Platform builds (you don't own the stack)**
| Skill | Fires on |
|---|---|
| **platform-wordpress** | WordPress — a signature plugin/child theme via theme.json, block styles, patterns, WP security + packaging (ships a theme.json). |
| **platform-adapters** | Shopify · Webflow · Squarespace · Wix · Ghost · Framer · Bubble — inject the signature through each platform's extension point, with its ceiling. |

**Verify & ship**
| Skill | Fires on |
|---|---|
| **ux-verify** | render at breakpoints + axe-core a11y + signature eye-checks + an optional Core Web Vitals performance budget (ships `verify.mjs` + `perf.mjs`). |
| **ux-serve** | detect the stack, build, preview, deploy to the DESIGN.md target. |

## Commands
`/ux-new` (scaffold DESIGN.md + tokens) · `/ux-blueprint` · `/ux-audit` · `/ux-restyle` · `/ux-craft` (unslop / polish) · `/spec-new` (SDD) · `/app-check` (harden: validation + guardrails + security) · `/review` (AI code review) · `/ux-verify` · `/ux-perf` (Core Web Vitals budget) · `/ux-ship` · `/ux-showcase` · `/av-editor` (editable video project) · `/resolve-editor` (real footage in DaVinci Resolve) · `/capcut-handoff` · `/av-captions` · `/av-produce` · `/motionmaxx` (push the motion hard — ux-craft + av-editor) · `/vision-quest` (run the Marvel-AI agent hive on a goal).

## Vision Quest — the Marvel-AI agent hive & token strategy
A coordinated team modeled on the **Munder Difflin** harness (a GOD orchestrator, per-agent memory,
mailboxes, a shared blackboard, single-writer-per-file) and themed as Marvel AIs. **Vision** runs the
floor; the specialists do the work. Each agent runs in its own context, so its screenshots, grep dumps,
and search results **don't** cost main-thread tokens — only its short report returns. Live in `agents/`;
orchestrated by the `vision-quest` skill / `/vision-quest`.

| Agent | Role | Model | Delegate when | Why it saves tokens |
|---|---|---|---|---|
| **Vision** | orchestrator | opus | running a whole multi-step goal — decompose, assign, reconcile, gate | the conductor; keeps one coherent picture of state |
| **J.A.R.V.I.S.** | architect | opus | a complex/client feature needs real planning — blueprint, spec, constitution, tasks | hard reasoning, done once, up front |
| **F.R.I.D.A.Y.** | builder | sonnet | implementing a screen/component/feature/edit from the locked decisions | the workhorse; the bulk of the work |
| **E.D.I.T.H.** | verifier | sonnet (haiku-able) | checking a build — render + axe + signature eye-checks | screenshots + axe output stay in its context |
| **Ultron** | security | opus | a security / `app-check` pass over a repo | many greps stay isolated; only findings return |
| **U.** | researcher | sonnet (haiku-able) | any fan-out search or "what's the best X right now" (the Stark Video Analyzer) | search/page dumps stay out of the main thread |
| **D.U.M-E.** | reviewer | opus | reviewing a PR/diff before merge — puts out fires before they ship | diff reading + greps stay isolated; only findings return |

**Coordination:** `hive_init.sh` scaffolds `.vision-quest/` (blackboard + per-agent mailbox/memory). Vision
is the single writer of the blackboard; each agent writes only its own mailbox and memory; no agent touches
git; irreversible/costly steps wait behind a human approval gate. `hive_view.py` renders the hive as the **Mind Space** (default), the pixel **office** (`--view office`) or a control-room **ops-floor** (`--view dash`), and `--serve` keeps it live — each agent with live status, current task, and memory.

Rule of thumb: **Haiku** for mechanical/high-volume (run-and-summarize, single-fact lookup),
**Sonnet** for building and most review, **Opus** only for architecture and deep security reasoning.
The main thread orchestrates (as Vision) and stays lean; the subagents do the heavy, noisy work.

## A typical run
```
/ux-new a dashboard for clinic staff        → writes DESIGN.md, drops in the signature
"build the issues table and a settings form" → loads ux-data-table + ux-forms, builds from tokens
/ux-verify http://localhost:3000            → screenshots at 3 widths + a11y pass + eye-checks
/ux-ship                                     → build, preview, deploy to the DESIGN.md target
```

## Install

This folder is both the plugin **and** its own one-plugin marketplace (`twp`). Install it in your
Mac terminal:

```bash
claude plugin marketplace add ~/ux-system     # register the marketplace (once)
claude plugin install ux-system@twp           # install at user scope (every project)
claude plugin list                            # → ux-system@twp  ✔ enabled
```

- Skills auto-trigger by task; commands run **prefixed**, e.g. `/ux-system:ux-new`, `/ux-system:ux-craft`, `/ux-system:capcut-handoff`.
- **Edits apply on reload** — because the source is this local folder, changes take effect at the next session start or `/reload-plugins`; no version bump or reinstall needed.
- **Quick test without installing:** `claude --plugin-dir ~/ux-system` loads it for one session.
- **Scope:** user scope = every project on this Mac. Local plugins load in local Claude Code (terminal, desktop app, VS Code) — not in cloud sessions at claude.ai/code.
- **Share it later:** push this repo to GitHub, then others run `claude plugin marketplace add <owner>/ux-system` and `claude plugin install ux-system@twp`.

**Other SKILL.md agents (Cursor/Codex/OpenCode):** copy `skills/<name>/` into the agent's skills dir.
**Verify needs** (once per project): `npm i -D playwright @axe-core/playwright && npx playwright install chromium`.

## Pair with
**shadcn-ui/ui** (MIT) or **radix-ui/primitives** (MIT) for component *code* — style them to the
signature tokens. These skills supply the decisions and the theme.

## Credit / license
Independent descriptions. Laws of UX (lawsofux.com) is CC BY-NC-ND — the named laws are referenced,
its prose is not reproduced.
