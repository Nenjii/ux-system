---
description: Verify, build, preview, and deploy to the target in DESIGN.md.
---
Run the end of the lifecycle. First load `ux-verify` and verify the build — if there are
serious/critical a11y issues or broken signature checks, stop and report, do not deploy.
If clean, load `ux-serve`: detect the stack, make a production build (confirm signature.css
shipped and Tailwind globs cover all templates), preview and re-verify, then deploy to the
DESIGN.md target using its CLI. Let the user handle any login/secret/billing step. Report the
deployed URL and append it with the date to DESIGN.md's decisions log.
$ARGUMENTS
