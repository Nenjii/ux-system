# Project Constitution — <project name>

Non-negotiable principles for this project. The agent reads this during specify, plan, and
implement, and it overrides convenience. This is the **guardrail set** — seeded from the
ux-system (signature + locked decisions + cross-cutting concerns). Amend deliberately; every
exception is logged in the Decisions section with a reason.

## Article I — The signature (design)
- The TWP signature is the only visual system: tokens from `signature.css`, the locked decisions in `ux-foundations`, the a11y floor (contrast 4.5:1 / 3:1, visible focus, never color alone). No hardcoded design values.

## Article II — Security by default (OWASP)
- Authorize **every action and every object** server-side; deny by default; never trust a client-sent id or role.
- Output-encode to stop XSS; parameterized queries only (no string-built SQL); no `eval`.
- Secure headers (CSP, HSTS, nosniff, frame-ancestors); debug off in prod; least-privilege DB role.
- Dependencies pinned and audited in CI.

## Article III — Encryption
- TLS everywhere + HSTS. Passwords hashed with **argon2/bcrypt** (never plain/md5/sha1).
- Sensitive data encrypted **at rest**; PII fields encrypted at the column/field level where feasible.
- 2FA available for privileged accounts. Don't invent crypto.

## Article IV — Idempotency & transactional integrity
- **Every state-changing endpoint accepts an idempotency key**; a retry or double-submit returns the first result, never a duplicate effect. (Backs the one-tap-one-charge UX.)
- Multi-step writes run in a DB transaction; external side effects (email, payment, webhooks) are keyed so they fire once.

## Article V — Validation
- One schema per shape; **client validates for UX, server validates for trust**; allowlist unknown fields; parse strictly; money as decimal, dates ISO.

## Article VI — Audit logging
- Every sensitive/privileged action is logged with **who · what · when · from where**, with an immutable trail.
- **Never log secrets or PII.** Errors to users carry a reference id; detail stays server-side.

## Article VII — Secrets & configuration
- Secrets live in env / a secret manager — **never in the repo**. `.env*` is gitignored and never committed; CI runs a secret scan; keys are rotated.
- No secret in a URL, log, or client bundle. The human holds the real secrets.

## Article VIII — High-throughput & resilience
- Public and auth endpoints are **rate-limited**; heavy or slow work goes on a **queue**, not the request path.
- DB uses connection pooling, indexes on filtered/joined columns, and keyset pagination for large sets.
- Network calls have timeout + backoff; repeated failures circuit-break; the system **fails safe, not open**.

## Article IX — Guardrails on failure
- Every state handled (empty, loading, error, offline, partial, denied, not-found, rate-limited).
- Error boundaries / global handlers with a recovery path; no white screen, no raw stack trace to users.

## Article X — Quality gate (done means verified)
- Before merge/ship: `code-review` (diff review vs this constitution), `ux-verify` (render + a11y + **performance budget**: LCP < 2.5s, CLS < 0.1, TBT < 200ms), and `app-check` (validation + guardrails + security) all pass. A feature isn't done until the spec's acceptance criteria are met and the gates are green.

## Article XI — Observable & reversible (done means watchable)
- Before a feature is called shipped it must be **watchable and revertible**: error tracking live on client + server, structured logs with the user-facing error id (never secrets/PII), and real-user monitoring (RUM) reporting LCP/INP/CLS.
- At least one SLO is defined with an alert on symptom/burn (not per-error noise), and a **rollback is documented and tested**; DB migrations are backward-compatible so code can revert without data loss. (See `app-observability`.)

## Decisions (amendments & logged exceptions)
- <date> — <article touched> — <what changed / exception granted> — <why>
