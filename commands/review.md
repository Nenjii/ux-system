---
description: AI code review of the current diff or a PR against the constitution + signature.
---
Load `code-review` and review what $ARGUMENTS points to — a PR number (`gh pr diff <n>`), a branch
diff, or the current staged/unstaged changes (`git diff`). Review the diff and its blast radius, not
the whole repo. Enforce the project's `constitution.md` if present (security + cross-cutting concerns:
secrets, idempotency, validation, audit, encryption, authz, throughput) and the TWP signature (tokens
not hardcoded, states, a11y). Verify each finding; be low-noise. Report findings ranked by severity
with `file:line` + a concrete fix, then a verdict (approve / comment / request-changes) and the
blocker count. For a big or self-contained diff, delegate to the `twp-reviewer` agent to keep the
diff-reading out of the main thread. Post to the PR only if asked.
$ARGUMENTS
