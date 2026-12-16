---
name: code-review
description: AI code review of a diff or pull request — like CodeRabbit, but tuned to this project's constitution and signature. Reviews changed code for correctness, security + the cross-cutting concerns, signature/a11y adherence, simplification, performance, and test coverage; reports findings ranked by severity with file:line and a concrete fix. Use when reviewing a PR, a diff, or staged changes, or to run review as a quality gate before merge. Ships a GitHub Action for automatic PR review. Pairs with app-security, app-spec-kit, ux-foundations.
---

# Code review (your rules, not a generic bot)

Review the **diff**, not the whole repo — what changed and its blast radius. The difference from a
generic AI reviewer (CodeRabbit, Greptile): this one enforces **your `constitution.md`** and the
**TWP signature**, so it catches the project-specific things a hosted bot can't know. Keep it
**low-noise** — the top complaint about AI reviewers is nitpicking; report what matters, skip style
the formatter already handles.

## What to review (categories, in priority order)
1. **Correctness / bugs** — logic errors, off-by-one, null/undefined, race conditions, wrong state, broken edge cases. Give a concrete failing scenario (inputs → wrong output).
2. **Security + cross-cutting concerns** (from the constitution / `app-security`):
   - secrets added to the repo / logged / in a URL; `.env` tracked
   - authz on every new object/action (IDOR); no trust in client id/role
   - **idempotency** on a new state-changing endpoint; input **validation** server-side + allowlist
   - **audit logging** for a new privileged action; no secrets/PII in logs
   - injection (parameterized queries), output encoding (XSS), encryption where required
   - new public endpoint rate-limited; heavy work queued
3. **Signature / a11y adherence** — hardcoded colors/sizes/timing instead of tokens; missing states (focus, error, loading, empty); contrast; color-alone meaning; keyboard/focus.
4. **Error handling / guardrails** — unhandled failure paths, swallowed errors, stack traces leaked to users, no timeout/retry on a network call.
5. **Simplification** — dead code, duplication, needless complexity, a simpler equivalent.
6. **Performance** — N+1 queries, unbounded loops/lists, missing index, large sync work on the request path.
7. **Test coverage** — new logic without tests; a bug fix without a regression test.

## How to review (so it's trustworthy, not noisy)
- **Verify before reporting.** Only report a finding you can substantiate from the code; if unsure, say "worth checking", don't assert. Don't invent problems to look thorough.
- **Rank by severity:** `blocker` (ship-stopper: security hole, data loss, broken feature) › `high` › `medium` › `low`. Lead with blockers.
- **One finding per line**, as: `[severity][category] file:line — the problem — the concrete fix`. Reference the constitution article when it applies.
- **No praise padding, no restating the diff.** If the change is clean, say so in one line and stop.
- Skip anything a linter/formatter owns (quotes, spacing) unless it's not configured.
- End with a verdict: **approve / comment / request-changes**, and the blocker count.

## Running it
- **Inline / local:** `git diff` (or `git diff main...HEAD`) → review the changed hunks → report. Or `/review`.
- **A PR:** `gh pr diff <n>` to get the diff; post the summary with `gh pr comment`, or inline comments via the GitHub API if asked.
- **Automatic on every PR:** ship `assets/code-review.yml` (a GitHub Action using the Claude Code action) so each PR gets reviewed against the constitution — the CodeRabbit-style automation, self-hosted. Needs an `ANTHROPIC_API_KEY` repo secret.
- If the host provides a structured findings tool (e.g. `ReportFindings`), emit through it; otherwise markdown.

## When to use a hosted bot instead
If the client/team wants zero-setup, learns-your-prefs, polished PR UX and will pay — **CodeRabbit**
(hosted) or the open self-hostable **Qodo PR-Agent** / **Kodus** are fine, and can run alongside this.
Use this skill when you want review against *your* constitution and signature, free and in-repo, or
as the local pre-push gate before a PR even opens.

## Checklist
- [ ] Reviewed the diff + its blast radius, not the whole repo
- [ ] Covered correctness, security + cross-cutting concerns, signature/a11y, errors, simplification, performance, tests
- [ ] Enforced the project's `constitution.md` where present
- [ ] Findings verified, ranked by severity, each with file:line + a concrete fix; low-noise
- [ ] Verdict + blocker count; part of the quality gate before merge
