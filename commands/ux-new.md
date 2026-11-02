---
description: Start a project on the signature — write DESIGN.md and drop in the signature tokens.
---
Begin the TWP signature lifecycle for this project.
1. Load the `ux-foundations` skill.
2. Ask one question only if the Design Read is unknown (who is this for?), then copy
   `assets/DESIGN.template.md` to `./DESIGN.md` and fill the Design Read + dials from the user's request.
3. Copy `assets/signature.css` and, if the repo uses Tailwind, `assets/tailwind.preset.js` into the
   project (e.g. `./twp/`), wire them up (import the CSS globally; add the preset to tailwind.config),
   and confirm the Tailwind content globs cover the real template paths.
4. Apply any token overrides from the Design Read. Report what you created and the next step (Build).
$ARGUMENTS
