---
description: Audit the current UI against the signature and report findings as severity + location + fix.
---
Load `ux-foundations` and run its master audit checklist against the target UI (the file(s) or
component in $ARGUMENTS, or the current selection/screen). Also load the matching component skill
(ux-data-table / ux-forms / ux-overlays / ux-feedback / ux-landing-page) and run its checklist.
Report one finding per line, ranked by severity, as `[severity] rule — where (file:line or selector) — the exact fix`.
Flag every de-AI tell. End with a one-line verdict: ship / fix-then-ship / blocked. Do not change code unless asked.
$ARGUMENTS
