---
name: ux-verify
description: Check a built UI against the signature instead of eyeballing it — render the page at the three breakpoints, screenshot each, run an axe-core accessibility pass, and report findings as rule + location + fix. Use after building or changing a screen, before shipping, or when asked to test/QA/audit a live UI. Turns the ux-foundations rules into automated checks. Pairs with a running dev server or preview URL.
---

# Verify (design & test)

Rules only matter if the output is checked against them. This is the Verify phase of the
lifecycle: render the real thing, look at it at every width, and run the accessibility pass —
then report precisely so the Build phase can fix.

A ready script lives at `assets/verify.mjs` (Playwright + axe-core). It is stack-agnostic:
it drives whatever your dev server or preview is serving, so it works for Next, Vite/React,
Laravel/Blade, or static HTML the same way.

## Run it
```bash
npm i -D playwright @axe-core/playwright      # once per project
npx playwright install chromium               # once
# start the app (next dev / vite / php artisan serve / any static server), then:
node twp/verify.mjs http://localhost:3000 / /pricing /dashboard
```
It writes full-page screenshots to `./twp-verify/` at **390 / 768 / 1280px** (the 640px
rule sits between the first two) and prints every WCAG 2.1 A/AA violation. It **exits non-zero
on serious/critical issues**, so you can wire it into a build gate or pre-deploy step.

## Performance budget (optional gate)
A second script, `assets/perf.mjs`, checks the signature performance budget on a live page.
It reuses the **same Playwright** as `verify.mjs` — no extra dependency — and is a *separate*
gate, so it never affects the a11y pass. Run it when performance matters (it's additive, not
required):
```bash
node twp/perf.mjs http://localhost:3000 / /pricing       # mobile, mid-tier throttle (default)
TWP_THROTTLE=0 node twp/perf.mjs http://localhost:3000 /  # measure without throttling
TWP_DESKTOP=1  node twp/perf.mjs http://localhost:3000 /  # desktop profile
```
It measures and gates on the lab-observable Core Web Vitals and exits non-zero if a hard budget
is blown:
- **LCP < 2.5s · CLS < 0.1 · TBT < 200ms** (TBT is the lab proxy for INP — INP is a *field*
  metric, validated live in prod via RUM, see `app-observability`).
- Initial **JS ≤ 170KB** is reported as an advisory warning, not a blocker.

Treat a blown budget like a serious a11y finding: fix before ship. INP, real LCP, and CLS on
actual devices are watched in production, not here.

## Then review (what the script can't see)
Open the screenshots and run the eye checks the automated pass misses — these are signature
rules, not generic a11y:
- One accent only; status is grey icons not colored pills; red count ≤1–2.
- Depth = surface value + 1px/8% border; **no shadows in dark mode**; nested radius = outer − gap.
- One primary action per view; one-primary / three-secondary hierarchy; everything aligned.
- Numbers tabular and right-aligned; UI 13px / rows 32px; ≤2 typefaces.
- At 390px: tables became cards, nav is bottom tabs, actions are in thumb reach, no horizontal scroll.
- None of the de-AI tells (see ux-foundations).

## Report format (always)
One finding per line, ranked by severity, so fixes are unambiguous:
```
[serious] color-contrast — .btn-secondary label 2.9:1 — raise ink-2 or darken fill to ≥4.5:1
[rule]    one-accent — two accent hues on dashboard — demote the purple KPI tiles to grey + icon
file:line when you can point to it; otherwise the selector or screenshot name.
```
Finish with a one-line verdict: ship / fix-then-ship / blocked.

## Checklist
- [ ] Rendered and screenshotted at 390 / 768 / 1280
- [ ] axe-core pass run; serious/critical = block
- [ ] Performance budget (`perf.mjs`) run when perf matters; LCP/CLS/TBT within budget
- [ ] Signature eye-checks done on the screenshots (accent, depth, hierarchy, mobile)
- [ ] Findings reported as severity + location + fix + verdict
