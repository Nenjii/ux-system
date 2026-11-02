---
description: Render the UI at every breakpoint, run the accessibility pass, and report findings.
---
Load `ux-verify` and run the Verify phase on the target (the preview/dev URL in $ARGUMENTS, or
start the dev server first). Use `assets/verify.mjs` to screenshot at 390/768/1280 and run the
axe-core pass. Then do the signature eye-checks on the screenshots (accent, depth, hierarchy,
mobile, de-AI tells). Report findings as `[severity] rule — location — fix` and a one-line
verdict. Serious/critical a11y = blocked.
$ARGUMENTS
