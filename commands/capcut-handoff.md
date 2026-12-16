---
description: Prep an event edit for CapCut — organize clips, captions, OBB/CBB, and lay down a CapCut draft.
---
Load `capcut-handoff`. For the edit in $ARGUMENTS, prep it for finishing by hand in CapCut: organize/
rename clips, generate captions (Whisper → SRT), and build opening/closing billboard titles. Use
`capcut_draft.py` to lay down a CapCut draft (clips end-to-end + OBB/CBB) the user opens and finishes —
`--vertical` for reels, `--draft-folder` to drop it straight into CapCut's projects. Flag that the
draft format is unofficial/version-fragile. The creative cut stays the user's. Pairs with
`resolve-editor` (the deep route), `av-editor` (titles), `av-production` (captions).
$ARGUMENTS
