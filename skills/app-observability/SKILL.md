---
name: app-observability
description: Know what the app is doing in production and be able to undo a bad deploy — error tracking, structured logs, real-user monitoring (RUM) for Core Web Vitals, SLOs with alerts, and a documented rollback. Use when wiring monitoring before launch, setting up error/alerting, measuring real-user performance, or defining what "healthy" means and when to roll back. The production-watch layer that closes the loop with ux-verify (which checks before ship; this watches after). Pairs with app-guardrails (the errors it catches) and app-security (never log secrets/PII).
---

# Observability — watch it in prod, and be able to roll back

`ux-verify` checks the build *before* ship; this skill watches it *after*. A feature isn't done
when it passes the gate — it's done when you can **see it working in production and revert it in
minutes if it isn't.** Observability is three signals (logs, metrics, traces) plus error tracking
and real-user data, tied to a rollback you've actually tested.

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| Error tracking | **Sentry** (or GlitchTip self-hosted) on frontend **and** backend; release-tagged + source maps so a stack trace maps to real code |
| Logs | **structured** (JSON) with context: request id, user id, route, latency, error id — the same error id shown to the user (app-guardrails). **Never log secrets or PII** (app-security) |
| Real-user perf | **RUM** via `web-vitals` → LCP, **INP**, CLS from real sessions (this is where INP is validated — `ux-verify` can't measure it in the lab) |
| Metrics | the four golden signals — **latency, traffic, errors, saturation**; per route + overall |
| Traces | distributed tracing (OpenTelemetry) once there's more than one service, so a slow request is attributable |
| SLOs | define 2–3: e.g. **99.9% availability**, **p95 API < 400ms**, **error rate < 1%**; alert on the budget burn, not every blip |
| Alerts | alert on **symptoms users feel** (error-rate spike, latency, down), route to one channel, with a runbook link — no noisy per-error pages |
| Dashboards | one screen: request rate, error rate, p50/p95 latency, CWV, recent deploys marked on the timeline |
| Rollback | **one documented, tested command/flow** to revert the last deploy; DB migrations are **backward-compatible** so code can roll back without data loss |
| Deploy safety | health check + smoke test post-deploy; **canary or staged** rollout for risky changes; auto-rollback on a failed health check where the platform supports it |

## Patterns
- **Release correlation:** tag every error and metric with the release SHA; when error rate jumps right after a deploy, the cause is obvious — and rollback is the first move, diagnosis second.
- **Error id end-to-end:** the id in the user's "something went wrong (ref 7F3A)" is the same id in the log and the Sentry event. One search, full context.
- **RUM wiring:** ship `web-vitals`, send LCP/INP/CLS (+ route) to your backend or Sentry/analytics; watch the field numbers against the `ux-verify` budget — field is the truth, lab is the gate.
- **SLO burn alert:** alert when you're spending the error budget too fast (e.g. 2% of monthly budget in an hour), not on single errors. Quiet when healthy, loud when genuinely wrong (the signature philosophy, applied to ops).
- **Backward-compatible migrations:** expand-then-contract — add columns/tables, deploy code that writes both, backfill, then remove the old — so any step can roll back.

## Per stack
- **Next/React** → `@sentry/nextjs` (client + server + source maps); `web-vitals` for RUM; Vercel/host analytics for request metrics; deploy markers from CI.
- **FastAPI** → `sentry-sdk` + OpenTelemetry (`opentelemetry-instrumentation-fastapi`); JSON logging (`structlog`); `/health` + `/ready` endpoints; Prometheus/OTel export to the host.
- **Laravel** → `sentry/sentry-laravel`; structured logging channel; Telescope in staging (never public in prod); queue + horizon metrics; health route for the load balancer.

## Rollback runbook (fill per project in DESIGN.md)
1. Detect — alert fires / error rate crosses SLO.
2. Decide — revert first, diagnose after; note the release SHA.
3. Revert — `<the one command>` (platform redeploy of previous SHA / `git revert` + deploy).
4. Verify — health check + smoke test green; error rate back under SLO.
5. Write it up — what shipped, what broke, the fix forward (feeds the constitution's Decisions log).

## Checklist
- [ ] Error tracking on frontend + backend, release-tagged, source maps uploaded
- [ ] Structured logs with request/user/error id; **no secrets or PII** in logs
- [ ] RUM shipping real LCP/INP/CLS; watched against the ux-verify budget
- [ ] 2–3 SLOs defined; alerts on symptom/burn, not per-error noise; one dashboard
- [ ] Rollback command documented **and tested**; migrations backward-compatible
- [ ] Post-deploy health check + smoke test; canary/staged for risky changes
