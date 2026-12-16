---
name: reanimate
description: Reverse-engineer an animation from almost any file type into an editable motion spec you can rebuild. Recovers duration, fps, scene cuts, per-scene camera/subject motion and easing hints from video/GIF, or parses Lottie / animated-SVG / CSS structure directly. Use when you have a reference animation — a reel, a title sequence, an OBB, a motion graphic, a Lottie — and want to recreate or edit it in your own tools. Rebuilds into Remotion (av-editor), Blender 3D, CSS (ux-web-motion), Lottie, or a CapCut draft (capcut-handoff) — ships bridge scripts to Blender and Remotion. Ships a tested reanimate.py. Pairs with av-editor, capcut-handoff, resolve-editor, ux-craft.
---

# reanimate — reverse-engineer an animation into something you can edit

Point it at a reference animation and it recovers the **motion** as a spec you rebuild in your own
tools. Structured inputs parse directly (high fidelity); rasterized inputs recover the motion —
timing, cuts, camera/subject moves, easing — not the original vector layers.

## File-type matrix
| Input | How | Fidelity |
|---|---|---|
| **Lottie** (`.json`) | parse layers / keyframes / easing directly | **high** — rebuild or edit exactly |
| **Animated SVG / CSS** | read `<animate>` / `@keyframes` + timing functions | **high** |
| **CapCut draft / Remotion project** | read the structured spec (via capcut-handoff / av-editor) | **high** |
| **Video** (`.mp4/.mov/.webm/.mkv`), **GIF**, **WebP/APNG** | `reanimate.py`: cuts + per-scene motion hint, `motion-track.py` for element paths | motion recovered, **not** source vectors |
| **After Effects `.aep`** | proprietary binary — export to **Lottie** (bodymovin) or a video first, then use the matching row | n/a directly |

## Extract — `reanimate.py`
```bash
pip install opencv-python-headless numpy        # + ffmpeg on PATH for video/gif
python reanimate.py reference.mp4 --out motion-spec.json   # video/GIF → motion spec
python reanimate.py animation.json                         # Lottie → parsed structure
```
`motion-spec.json` gives duration, fps, size, **scene cuts (s)**, and per scene a **motion hint**
(camera pan/tilt, zoom in/out, subject moving, static) with flow/zoom scores and the moving
fraction. **Tested:** scene-cut timing, camera-pan direction, and Lottie layer/keyframe recovery.

## Recover a precise element path
For one moving element (a logo, a lower-third, a tracked subject), use the tracker from
`resolve-editor`:
```bash
python motion-track.py reference.mp4 --bbox X,Y,W,H --out track.json   # per-frame path, normalized
```
Then fit a **cubic-bezier** to the position-over-time curve to name the easing.

## Read the timing & easing (the craft)
Map the recovered timing to `ux-craft` principles: entrance easing (ease-out, < 300ms), stagger (ms
between items), hold, exit (≈20% shorter). The spec's cuts + a tracked path give you the real
numbers to reproduce — not eyeballed.

## Rebuild — pick a target
- **Editable code-as-video → `av-editor` (Remotion):** scenes → `Sequence`s, cuts → `TransitionSeries`, camera/zoom → `interpolate`/keyframes (Ken Burns), a tracked path → position keyframes.
- **3D → Blender (`bpy`):** camera move, 3D title/OBB, tracked object path — edit the move in 3D and render alpha.
- **Web → `ux-web-motion` (CSS / Web Animations):** keyframes + the fitted `cubic-bezier`.
- **Vector → Lottie:** edit or re-express the parsed Lottie directly.
- **CapCut edit → `capcut-handoff`:** scenes/cuts → `edit.json` clips (+ beat-cut); pan/zoom → Ken Burns; titles → OBB/CBB.

## Connect to Blender & Remotion (two bridges)
The spec feeds straight into both an editable 3D scene and an editable code-video — two assets ship
with this skill. Run `reanimate.py` first; both bridges read its `motion-spec.json` (and an optional
`track.json` from the tracker).

**→ Blender — `assets/reanimate_to_blender.py`** (edit the motion in 3D)
```bash
blender --background --python reanimate_to_blender.py -- motion-spec.json [track.json] \
        [--title "Nen & Rhea"] [reference.mp4]
```
Builds a `.blend` at the spec's fps/size with **all three roles**: a **camera** keyframed from each
scene's pan/tilt/zoom hint; a **3D FONT title/OBB** with a scale intro (the `--title`); and, if you
pass `track.json`, a **marker keyframed along the tracked path**. A `reference.mp4` is loaded as a
movie clip so you can run Blender's **native Camera Tracker → Solve** for a real match-moved 3D
camera — the hint camera is the fast first pass, the solver is the accurate one. `film_transparent`
is on, so you **render alpha** (PNG seq / ProRes 4444) to composite.

**→ Remotion — `assets/ReanimatedVideo.tsx`** (edit the motion as code-video)
Drop it into an `av-editor` scaffold with `motion-spec.json` in `public/`. Each scene becomes a
`<Sequence>`; the motion hint replays as a Ken Burns transform you tune by hand. Pass reference
footage as `footage` to see it under the move (`<OffthreadVideo>` with `startFrom`), or leave it off
for a motion-only block. Wiring is in the file header (`Root.tsx` `<Composition>`). Type-checked
against remotion 4.0.489.

**The pipeline (both together):** Blender renders the 3D layer (title/camera/tracked object) to
**alpha**, Remotion composites that over the footage and the rest of the edit — `<OffthreadVideo>`
the alpha sequence on top of the scene. So: `reanimate.py` recovers the move → Blender gives you an
editable, optionally match-moved 3D pass → Remotion assembles the final, editable composite. Either
bridge works alone; chain them when you want 3D depth on a real shot.

## Honest limits
- From **rasterized video/GIF** you recover *motion* — timing, cuts, pan/zoom/subject, easing — **not** the original vector layers, fonts, or hidden/occluded elements. A visual rebuild is an approximation unless you also have the source assets.
- **`.aep`** is proprietary; export to Lottie or video first.
- Motion hints come from **downscaled optical flow**: direction is reliable, **pan-vs-zoom is approximate** — verify against the reference. For exact element motion, use the tracker.

## Workflow
1. Identify the file type (matrix above).
2. Extract — `reanimate.py` (video/Lottie); add `motion-track.py` for specific element paths.
3. Read the timing/easing → map to `ux-craft`.
4. Rebuild in the chosen target; **check side-by-side** with the reference and iterate.

## Checklist
- [ ] Source type identified; right extractor used (parse vs motion-recover)
- [ ] Spec has duration / fps / cuts + per-scene motion
- [ ] Key element paths tracked where needed; easing fitted to a cubic-bezier
- [ ] Rebuilt in the chosen target (Remotion / Blender / CSS / Lottie / CapCut)
- [ ] For 3D-on-footage: Blender alpha pass composited in Remotion; camera solved (not just hinted) where accuracy matters
- [ ] Verified against the reference; honest about what's recovered vs approximated

## Notes
`reanimate.py` needs ffmpeg + OpenCV for video/GIF; Lottie parsing needs no extra deps. Ships two
rebuild bridges — `reanimate_to_blender.py` (`bpy`, runs inside Blender) and `ReanimatedVideo.tsx`
(Remotion). Pairs with `av-editor` (rebuild as editable video), `capcut-handoff` (rebuild as a CapCut
edit), `resolve-editor` (the `motion-track.py` tracker), `ux-web-motion` (CSS rebuild), and `ux-craft`
(name the motion principles and easing).
