---
description: Scaffold or edit an editable, layered video project (Remotion + localhost Studio).
---
Load `av-editor`. If $ARGUMENTS describes a new video, copy `assets/scaffold` into the project,
wire the signature tokens, set the opening/closing billboards, content scenes, kinetic title,
captions, and transitions, then tell the user to run `npm install && npm run studio` to open the
editor on localhost. If it points at an existing twp-video project, edit the composition/components
to make the requested change (layers, text, tracking, matte, transitions, audio) — keeping every
value sourced from `signature.ts`. Use `assets/motion-track.py` for subject tracking and
`scripts/matte.mjs` for background removal only when the shot needs them. Finish with the right
render preset (16:9 / 9:16 reel / 1:1). Pairs with `av-production`, `ux-showcase`, `ux-craft`.
$ARGUMENTS
