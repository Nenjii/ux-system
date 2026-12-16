---
description: Measure the Core Web Vitals performance budget on a live page and gate on it.
---
Load `ux-verify` and run the performance budget on the target (the preview/dev URL in $ARGUMENTS,
or start the dev server first). Use `assets/perf.mjs` — it reuses the same Playwright as the a11y
pass, no extra dependency. It measures the lab-observable Core Web Vitals under a mid-tier mobile
throttle and gates on **LCP < 2.5s · CLS < 0.1 · TBT < 200ms** (TBT is the lab proxy for INP; INP
itself is validated live in prod via `app-observability`). Initial JS > 170KB is an advisory
warning, not a blocker. Run mobile by default; add `TWP_DESKTOP=1` for the desktop profile or
`TWP_THROTTLE=0` to measure unthrottled. Report each metric as value + budget + ok/OVER and a
one-line verdict (ship / fix-then-ship). A blown Core Web Vital = fix before ship.
$ARGUMENTS
