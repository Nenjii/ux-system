---
name: app-spec-kit
description: Spec-Driven Development (SDD) with guardrails — write the spec and a project constitution first, then plan, tasks, and implement against them, with the constitution as the non-negotiable guardrail the build can't cross. Use for a complex feature or a client/team project where the spec should be the source of truth, or when the user asks for Spec Kit / SDD / a spec-first workflow / guardrails. Ships a constitution.md seeded with the signature + cross-cutting concerns (encryption, idempotency, audit, secrets, throughput). Pairs with ux-blueprint, app-security, app-data, app-guardrails.
---

# Spec-Driven Development (SDD) + guardrails

Spec-Driven Development makes the **spec the source of truth** and the **constitution the
guardrail**: you define the principles and the what/why before any code, so the implementation
can't quietly drift. It's GitHub **Spec Kit**'s model, and it fits the ux-system cleanly — the
signature, the locked decisions, and the cross-cutting concerns *are* the constitution.

Use it for a complex feature, or client/team work where the spec must be agreed and durable; skip
it for a small change (just build). It sits inside the lifecycle at **Blueprint → Build**: the
blueprint is the layout, the spec is the behavior, the constitution is the guardrail over both.

## The guardrail: the constitution (do this first, once per project)
Create `constitution.md` (template in `assets/`) — the **non-negotiable principles** the agent
honors during specify, plan, and implement. It ships seeded with the cross-cutting concerns so
they can't be forgotten:
- **Encryption** (TLS, argon2/bcrypt, at-rest + field encryption, 2FA)
- **Idempotency** (every state-changing endpoint keyed; retries never duplicate)
- **Validation** (one schema, server-authoritative, allowlist)
- **Audit logging** (who/what/when, immutable, never logs secrets/PII)
- **Secrets & env** (never in the repo, `.env` gitignored, rotated, CI secret scan)
- **High-throughput** (rate limits, queues, pooling, keyset pagination, circuit-break)
- **Security by default** (OWASP), the **signature**, and the **quality gate** (`ux-verify` + `app-check`).
Amend it deliberately; log every exception with a reason. For ux-system projects, seed it from
`ux-foundations` (the locked decisions) + `DESIGN.md`.

## The SDD loop (per feature)
Mirrors Spec Kit's commands; run them in order:
1. **Constitution** — the guardrails above (once per project, then referenced).
2. **Specify** — the *what & why*: user stories, requirements, acceptance criteria. **No tech choices** here. (Pairs with `ux-blueprint` for the layout side.)
3. **Clarify** — resolve the underspecified bits with targeted questions **before** planning (cheap now, expensive later).
4. **Plan** — the *how*: stack, architecture, data contracts, against the constitution. For ux-system projects the stack defaults are already locked in `ux-foundations`.
5. **Tasks** — break the plan into small, testable, ordered tasks.
6. **Analyze** — check the spec, plan, and tasks are consistent and the constitution is satisfied (every cross-cutting concern has a task); fix gaps before building.
7. **Implement** — build task by task, from the signature tokens, honoring the constitution. Then the **quality gate**: `ux-verify` + `app-check` must pass.

## Running it (two ways)
- **GitHub Spec Kit** (full tooling): `uvx --from git+https://github.com/github/spec-kit specify init` scaffolds `.specify/` with templates and the `/speckit.*` commands (constitution, specify, clarify, plan, tasks, analyze, implement). Use when the team wants the standard toolchain.
- **Lightweight in-repo** (no extra tooling): keep `constitution.md`, `spec.md`, `plan.md`, `tasks.md` in a `/specs/<feature>/` folder and work through them in order. Enough for solo/client work.

## Why the constitution is the real win
A spec tells the build *what*; the constitution stops the build doing it *unsafely*. The idempotency,
audit, secrets, and encryption articles are exactly the cross-cutting concerns that get skipped
under deadline — pinned here, every feature's `analyze` step must show a task for each.

## Checklist
- [ ] `constitution.md` exists, seeded with the cross-cutting concerns + the signature; exceptions logged
- [ ] Spec written (what/why + acceptance criteria), tech-free; clarified before planning
- [ ] Plan honors the constitution; tasks are small, ordered, testable
- [ ] Analyze confirms every constitution article (esp. encryption, idempotency, audit, secrets, throughput) has a task
- [ ] Implemented from the signature; quality gate (`ux-verify` + `app-check`) green before done
