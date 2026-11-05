# Storyboard — <video title>

Plan every beat before you shoot. Fill the "on-screen", "voiceover/caption", and "b-roll/capture"
columns, then capture to match and assemble with `av-production/produce.sh`. Keep each beat to ONE
idea. Target length 45–90s (under 30s for a social short). Framework: **Showcase Arc** (default) —
or swap to StoryBrand (pitch) / Hook–Retain–Reward (short). Red = the problem, accent = the fix.

| # | Beat (job) | Time | On-screen (what we see) | Voiceover / caption | B-roll / capture | Open loop → next |
|---|---|---|---|---|---|---|
| 1 | **Hook** — stop the scroll | 0–3s | the result / a bold claim on a clean product shot | one line, the outcome | hero shot or the "after" | "how?" |
| 2 | **Problem + reveal** — name pain, turn to the product | 3–12s | the old way (red), then cut to the product | the cost in time/money/frustration → "there's a better way" | the painful before; then the app appears | "what does it actually do?" |
| 3 | **How it works** — show it, 2–3 steps | 12–55s | live app, annotated in the signature (pins, callouts, accent, cursor) | one step at a time, plain language | screen capture (Playwright/OBS) at target aspect | "does it really work?" |
| 4 | **Mind-blowing result** — the payoff | 55–72s | one real metric / before-after / finished output, held 1s | the "whoa" in a sentence | the result on screen | "where do I get it?" |
| 5 | **Outro** — who + the one line | 72–82s | signature title card | who it's for + the value line | — | — |
| 6 | **CTA** — one next step | 82–90s | one CTA (link / try it / contact) | say the one action | brand mark | — |

## Assets checklist (gather before assembling)
- [ ] Screen captures per "How it works" step, at the target aspect
- [ ] The result shot (metric / before-after / output)
- [ ] Voiceover recorded, OR caption-only plan (muted-legible)
- [ ] Music bed (licensed) — will be ducked under voice
- [ ] Signature title card for hook/outro (the accent, mono metrics)
- [ ] Any sourced footage is owned/licensed (av-production Rights)

## Assemble
`av-production/produce.sh master.mp4 --target reel --music bed.mp3 --burn`
(cut dead air with `--cut`; soft captions by default for YouTube/seminar). Proofread the SRT.
