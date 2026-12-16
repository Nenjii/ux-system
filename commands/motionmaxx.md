---
description: Push the motion on a clip, component, or composition hard — chains ux-craft (the 12 animation principles + de-slop) with av-editor (kinetic type, speed ramps, audio-reactive) for maximum, still-signature motion.
argument-hint: "[target: a clip / component / Remotion comp / description]"
---

Dial the motion up on: **$ARGUMENTS**

This is "motionmaxxing" — take something that moves flatly and make it *move*, without tipping into
AI-slop. It chains two skills; don't reinvent their content, load and apply them:

1. **Load `ux-craft`** and apply the 12 animation principles to the target: anticipation before the big
   move, follow-through/overlap on exits, squash-stretch and arcs where natural, ease-in/out (no linear),
   secondary motion, staging, timing/spacing with real stagger (ms between items). Run the de-slop pass —
   kill the tells (uniform fades, dead-linear tweens, everything entering at once, no settle).

2. **Load `av-editor`** (for video/motion) or stay in CSS/Web Animations (for UI) and push:
   - **speed ramps** on the beats/energy peaks (`resolve-editor/assets/music_energy.py` → `ramps[]` if there's music),
   - **kinetic typography** on titles/OBB — words hit on the beat, not a lazy fade,
   - **audio-reactive** scale/shake on transients where it fits,
   - **snappier timing** overall: shorter holds, sharper eases, more overshoot — then one beat of settle.

3. **Stay signature, not noisy.** More motion, same restraint: motion serves the moment, exits are ~20%
   shorter than entrances, nothing jitters for its own sake. If it reads as "a lot happening," pull back 10%.
   For a cinematic deliverable, respect the `cinetic` preset — ramps and slow-mo land on the real impacts.

4. **Show the before/after** and say what you changed (which principles, where the ramps/accents landed),
   so the move is a decision, not a vibe.

If `$ARGUMENTS` is empty, ask what to motionmaxx (a clip, a component, a Remotion composition, or a described idea).
