# twp-video — your editable video project

A **project**, not a flat file. Every layer, text element, and transition stays visible and
editable — in a real editor on `localhost`, and in code. Built on [Remotion](https://remotion.dev),
styled to the TWP signature.

## Open the editor
```bash
npm install
npm run studio          # → http://localhost:3000  (timeline, layers, live preview, props panel)
```
In Studio you get a timeline, a scrubbable preview, and a **props panel** (title, CTA, accent,
captions) you can change live — no code. Edit `src/*` and it hot-reloads.

## What's in the timeline (`src/MainVideo.tsx`)
- **Opening billboard** → content scene → **closing billboard (CTA)**, joined by transitions
- a **kinetic title** (word-by-word, ease-out — `src/components.tsx` → `KineticText`)
- a **caption track** (edit cues in the props panel)
- an optional **tracked overlay** that pins a label to a moving subject (toggle `showTrackedOverlay`)

## Render out
```bash
npm run render          # 1920×1080 MP4 → out/video.mp4
npm run render:reel     # 1080×1920 vertical reel
npm run render:square   # 1080×1080
npm run still            # a thumbnail PNG
```

## Add your footage
Drop a file in `public/` and add it to the content scene:
```tsx
import { OffthreadVideo, staticFile } from "remotion";
<OffthreadVideo src={staticFile("footage.mp4")} />
```

## Motion tracking (follow a subject)
```bash
python ../motion-track.py public/footage.mp4 --bbox X,Y,W,H --out public/track.json
```
Then flip `showTrackedOverlay` on — the label follows `track.json`. For hard tracks, use CoTracker3
(see the skill). The included `public/track.json` is sample data so the overlay works out of the box.

## Background removal
```bash
node scripts/matte.mjs public/footage.mp4 public/foreground.webm
```
Composite the transparent `foreground.webm` over any signature background. (Needs a GPU; fallbacks in
the script header.)

## Make it yours
`src/signature.ts` holds the TWP tokens (colors, font, motion). Change them in one place and the whole
video follows. This project pairs with the `av-editor` skill, which documents every feature.
