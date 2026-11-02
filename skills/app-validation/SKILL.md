---
name: app-validation
description: Validate data and input correctly — one schema as the source of truth, client validation for UX and server validation for trust, strict parsing, allowlists, sanitize-then-encode. Use when accepting any user input, defining an API request/response shape, handling a form submit on the backend, parsing query params or uploads, or deciding how/where to validate. The data-integrity half of ux-forms (which covers the on-screen field UX). Pairs with app-security.
---

# Input & data validation

`ux-forms` makes validation *feel* right on screen (on blur, green check, field states). This
skill makes it *be* right: never trust the client, validate at every boundary, one schema as the
source of truth. The two work together — the same rules drive the field UI and the server check.

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| Source of truth | **one schema** per shape; the client and server validate against the same rules |
| Where | client = UX (fast feedback), **server = trust** (authoritative); re-validate everything server-side |
| Unknown fields | **allowlist** — reject fields you didn't define (never a denylist) |
| Order | validate → normalize (trim, canonicalize) → store; **encode on output**, don't sanitize instead of encoding |
| Strictness | parse strictly: numbers are numbers, dates are ISO, enums are from the set; reject, don't coerce silently |
| Money | integer minor units or decimal — **never float** |
| IDs from the client | suspect — **authorize every object access** (prevent IDOR; see app-security) |
| Files | validate by **content type, not extension**; size cap; store outside webroot; randomized names |
| Errors out | structured, per-field — the shape `ux-forms` maps to field states |
| Failure mode | reject on invalid; never store partial/unvalidated data |

## Per stack (your three)
- **React / Next + TS** → **Zod** (or Valibot). Define the schema once, use it for the form (`zodResolver`) and the API route handler. `z.infer` gives the type for free. Share the schema module client+server.
- **FastAPI** → **Pydantic** models as request bodies; FastAPI rejects bad input automatically with 422. Add validators for business rules; use `Field(..., ge=, le=, max_length=)` for bounds.
- **Laravel** → **FormRequest** classes (`rules()`), or `$request->validate([...])`. Returns structured errors the Blade/Inertia form maps to fields. Use `Rule::in`, `exists`, `unique`, `confirmed`.

## What to validate (every input)
Shape (fields present), type, range/length, format (email/URL/UUID/date), enum membership,
cross-field rules ("end after start"), and **business rules** ("this SKU exists and is active").
Boundary values on purpose: empty, zero, negative, huge, duplicate, unicode, whitespace-only.

## Checklist
- [ ] One schema drives both the form and the server; server re-validates everything
- [ ] Allowlist fields; reject unknowns; parse strictly (no silent coercion)
- [ ] Validate → normalize → store; encode on output (XSS); never sanitize-instead-of-encode
- [ ] Money as integer/decimal, not float; dates ISO; enums from the set
- [ ] Files validated by content + size + stored safely; client IDs authorized server-side
- [ ] Structured per-field errors returned; no partial/unvalidated writes
