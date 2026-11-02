---
description: Harden pass — audit validation, error/edge handling, and security before shipping.
---
Run the Harden checkpoint on the target (files/feature in $ARGUMENTS or the current app). Load
`app-validation`, `app-guardrails`, and `app-security` and check the code against each skill's
checklist. Report findings grouped by tier, each line as `[severity] rule — where (file:line) — the fix`,
with OWASP category tagged for security findings. Flag anything that trusts client input, skips
server-side validation/authorization, concatenates SQL, leaks internals in errors, or puts secrets
in the repo. End with a one-line verdict: ship / fix-then-ship / blocked. Do not change code unless asked.
$ARGUMENTS
