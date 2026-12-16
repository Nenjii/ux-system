---
name: app-guardrails
description: Handle errors, edge cases, and failure modes so nothing breaks ugly — every state covered, error boundaries, retries and timeouts, idempotency, rate limits, graceful degradation, and friendly errors that never leak internals. Use when wiring up error handling, catching edge cases, hardening a flow against failure, handling offline/empty/partial states, or reviewing what happens when something goes wrong. The "traps/guardrails" layer. Pairs with ux-feedback (the on-screen states), ux-offline (the offline capability), app-observability (the prod watch), and app-security.
---

# Guardrails — errors, edge cases & failure modes

`ux-feedback` designs how the empty/loading/error states *look*; this skill decides what the
system *does* when things go wrong, so a failure degrades gracefully instead of white-screening
or leaking internals. Assume every external call can fail, every input can be hostile, every
number can be zero or huge. This layer owns **OWASP A10:2025 — Mishandling of Exceptional
Conditions** (the new 2025 category): the signature fails safe, never leaks internals, and always
leaves a recovery path.

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| States to handle | **all of them**: empty, loading, error, offline, partial, permission-denied, not-found, rate-limited, timeout |
| On uncaught error | an **error boundary** (React) / global handler (FastAPI, Laravel) with a recovery path — never a white screen or a raw stack trace |
| Default on failure | **fail safe, not open** — deny/stop, don't expose or proceed |
| Network calls | **timeout + retry with backoff** (idempotent calls only); circuit-break repeated failures |
| Mutations / payments | **idempotency key** so a retry can't double-charge (backs the one-tap-one-charge UX) |
| Boundaries | cap pagination size, upload size, request size; **rate-limit** public endpoints |
| User-facing errors | friendly message **+ an error id**; the detail (stack, SQL, internals) is logged server-side, never shown |
| Boundary values | handle empty / zero / negative / huge / duplicate / unicode / whitespace explicitly |
| Non-critical dependency down | **degrade gracefully** — the page still works without the optional piece |
| Observability | structured logs with context (who/what/when/error id); the production watch — monitoring, RUM, SLOs, alerts, rollback — is owned by **`app-observability`** |

## Patterns
- **Error boundary + fallback UI:** wrap routes/sections; show the signature error state (ux-feedback) with a retry and a way back. Log the error with an id you also show the user ("Error ref: 7F3A").
- **Retry/backoff/timeout:** e.g. 3 tries, exponential backoff + jitter, hard timeout (say 10s); only retry idempotent GETs or keyed mutations.
- **Circuit breaker:** after N failures to a dependency, stop calling it for a cooldown and serve a degraded state.
- **Rate limiting:** per IP/user/token; return `429` with `Retry-After`; the UI shows a wait, doesn't spin forever.
- **Validate at the edge** (app-validation) so bad data never reaches the core; **authorize at the edge** (app-security) so forbidden actions stop early.
- **Idempotency:** client sends a key; server stores the result keyed by it; a repeat returns the stored result, not a second effect.

## Per stack
- **React/Next** → `ErrorBoundary` components; `fetch` with `AbortController` timeouts; a query lib (TanStack Query) for retry/backoff + cache; a top-level 500/404 page.
- **FastAPI** → `@app.exception_handler`, `HTTPException` with clean messages, middleware for request-id + timing, `slowapi` for rate limits.
- **Laravel** → the exception `Handler` (render friendly, log detail), `throttle` middleware, `report()`/`Log::` with context, custom 404/500 views.

## Checklist
- [ ] Every state handled (empty/loading/error/offline/partial/denied/not-found/rate-limited)
- [ ] Error boundary / global handler with a recovery path; no white screen, no raw stack trace to users
- [ ] Fail safe not open; network calls have timeout + backoff; repeated failures circuit-break
- [ ] Mutations idempotent; pagination/upload/request sizes capped; public endpoints rate-limited
- [ ] User errors show a friendly message + an error id; detail logged server-side
- [ ] Boundary values handled on purpose; non-critical deps degrade gracefully; errors logged + alerted
