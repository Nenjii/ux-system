---
name: app-security
description: Build secure by default — authentication, authorization, injection and XSS/CSRF defense, secrets, transport and headers, dependency and upload safety, logging and privacy, mapped to the OWASP Top 10. Use when adding login/sessions/roles, exposing an endpoint, handling secrets or uploads, setting HTTP headers, or hardening any app before it ships. This is the signature's spine: every build is secure by default. Pairs with app-validation, app-data, app-guardrails, and ux-serve.
---

# Secure by default

Security isn't a phase — it's the default posture of everything the signature builds. This is
defensive, standards-based secure-coding guidance, organized by the **OWASP Top 10**. Run it as
you build, not as a bolt-on, and again before `ux-serve` ships.

## Locked decisions (the algorithm), by OWASP category
| OWASP risk | Locked defense |
|---|---|
| **Broken access control** | authorize **on the server for every action and every object** (stop IDOR); deny by default; least privilege; never trust a client-sent role or id |
| **Cryptographic failures** | HTTPS everywhere + HSTS; encrypt sensitive data at rest; hash passwords with **argon2/bcrypt** (never md5/sha1/plaintext); don't invent crypto |
| **Injection** | parameterized queries / ORM bindings (SQLi — see app-data); never `eval` or build HTML/SQL from input; validate + allowlist (app-validation); **output-encode** to stop XSS |
| **Insecure design** | threat-model the feature; fail safe not open (app-guardrails); minimize attack surface and data collected |
| **Security misconfiguration** | secure headers (**CSP**, `X-Content-Type-Options: nosniff`, `frame-ancestors`/`X-Frame-Options`, `Referrer-Policy`); disable debug in prod; no default creds; least-privilege DB role |
| **Vulnerable dependencies** | pin versions; audit (`npm audit` / `pip-audit` / `composer audit`) in CI; update promptly; remove unused deps |
| **Identification / auth failures** | rate-limit + lockout/backoff on login; session cookies `HttpOnly` + `Secure` + `SameSite`, rotated on privilege change; short-lived tokens + refresh; offer MFA |
| **Software / data integrity** | verify third-party scripts (SRI); sign/verify critical data; CI from trusted sources only |
| **Logging / monitoring failures** | log auth + sensitive actions with context; **never log secrets or PII**; alert on anomalies; keep an audit trail |
| **SSRF** | validate and allowlist outbound URLs; block internal ranges; no user-controlled server-side fetch without checks |

## Cross-cutting
- **Secrets:** never in code or the repo — env vars / a secret manager; rotate; the **user handles the real secrets**, Claude never writes them into files or URLs.
- **CSRF:** tokens and/or `SameSite` cookies on every state-changing request.
- **Uploads:** validate content type (not extension), cap size, store outside the webroot with randomized names, never executable (ties to app-validation).
- **Rate limiting / abuse:** on public and auth endpoints (ties to app-guardrails); CAPTCHA/bot defense where it matters.
- **Privacy:** collect the minimum; encrypt sensitive at rest; honor consent and retention; don't put PII in logs or URLs.
- **Errors:** no stack traces, SQL, or internal paths in responses (ties to app-guardrails).

## Per stack (your three)
- **Laravel** → built-in CSRF middleware, `Hash` (bcrypt/argon2), **Gates/Policies** for authz, `$fillable` against mass-assignment, validation (app-validation), `php artisan` + `.env` for secrets, security headers via middleware.
- **FastAPI** → OAuth2 + JWT (or session) with `passlib[argon2]`; authz as a dependency on every protected route; Pydantic at the edge; `secure`/`starlette` middleware for headers; `slowapi` for rate limits.
- **React/Next** → **never store secrets client-side**; escape by default (don't `dangerouslySetInnerHTML` with user input); auth via httpOnly cookies, not localStorage tokens; CSP configured at the edge/serve layer.

## Checklist (run before shipping)
- [ ] Every action + object authorized server-side; deny by default; no trust in client role/id
- [ ] HTTPS + HSTS; passwords argon2/bcrypt; sensitive data encrypted at rest
- [ ] Parameterized queries; input validated + allowlisted; output encoded (no XSS); no eval
- [ ] Secure headers set (CSP et al.); debug off in prod; least-privilege DB role; no default creds
- [ ] Dependencies pinned + audited in CI
- [ ] Login rate-limited + lockout; session cookies HttpOnly/Secure/SameSite, rotated; MFA available
- [ ] Secrets out of the repo (env/secret manager), user-managed; CSRF on state-changing requests
- [ ] Uploads content-validated, size-capped, stored safely, non-executable
- [ ] Logs carry context but no secrets/PII; sensitive actions audited; errors leak nothing
