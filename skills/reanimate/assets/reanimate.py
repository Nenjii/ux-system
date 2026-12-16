#!/usr/bin/env python3
"""
reanimate — reverse-engineer an animation into an editable motion spec.

Point it at a reference animation and it recovers the *motion* — duration, fps, scene
cuts, and the dominant move per scene (pan / zoom / static) with direction — as a
motion-spec.json you rebuild in your tools (Remotion via av-editor, CSS via ux-web-motion,
a CapCut draft via capcut-handoff). Structured inputs (Lottie JSON) are parsed directly.

  pip install opencv-python-headless numpy       # + ffmpeg on PATH for video/gif
  python reanimate.py reference.mp4 --out motion-spec.json
  python reanimate.py animation.json             # Lottie → parsed directly

Honest limits: from rasterized video/GIF it recovers MOTION (timing, cuts, pan/zoom,
easing hints), not the original vector layers. After Effects .aep is proprietary — export
to Lottie or a video first. See SKILL.md for the reconstruction workflow.
"""
import argparse, json, os, subprocess, sys


# ---------- Lottie (structured, high fidelity) ----------
def do_lottie(path):
    d = json.load(open(path))
    if not ({"v", "ip", "op", "fr"} & set(d)):
        return None  # not a Lottie
    fr = d.get("fr", 30)
    ip, op = d.get("ip", 0), d.get("op", 0)
    layers = d.get("layers", [])
    def kf_count(layer):
        n = 0
        for prop in ("p", "s", "r", "o", "a"):  # position, scale, rotation, opacity, anchor
            k = layer.get("ks", {}).get(prop, {}).get("k")
            if isinstance(k, list) and k and isinstance(k[0], dict):
                n += len(k)
        return n
    return {
        "source": os.path.basename(path), "type": "lottie",
        "fps": fr, "duration": round((op - ip) / fr, 3) if fr else None,
        "size": [d.get("w"), d.get("h")],
        "layers": [{"name": l.get("nm", f"layer{i}"),
                    "kind": {1: "solid", 2: "image", 3: "null", 4: "shape", 5: "text"}.get(l.get("ty"), l.get("ty")),
                    "in": l.get("ip"), "out": l.get("op"), "keyframes": kf_count(l)}
                   for i, l in enumerate(layers)],
        "notes": "Structured Lottie — high-fidelity. Re-express layers/keyframes in Remotion or back to Lottie.",
    }


# ---------- Video / GIF (rasterized → motion recovery) ----------
def do_video(path, scene_thresh):
    import cv2, numpy as np
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit(f"Cannot open {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    ok, prev = cap.read()
    if not ok:
        sys.exit("Empty video")
    prev_s = cv2.cvtColor(cv2.resize(prev, (160, 90)), cv2.COLOR_BGR2GRAY)
    cuts, diffs, idx = [0], [], 1
    frames_gray = [prev_s]
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(fr, (160, 90)), cv2.COLOR_BGR2GRAY)
        d = float(np.mean(cv2.absdiff(g, prev_s))) / 255.0
        diffs.append(d)
        if d > scene_thresh:                 # hard cut
            cuts.append(idx)
        frames_gray.append(g); prev_s = g; idx += 1
    cap.release()
    total = idx
    cuts.append(total)
    # merge cut boundaries into scenes (drop tiny ones)
    bounds = sorted(set(cuts))
    scenes = []
    for a, b in zip(bounds, bounds[1:]):
        if b - a < max(2, int(fps * 0.2)):
            continue
        scenes.append((a, b))
    if not scenes:
        scenes = [(0, total)]

    def motion_of(a, b):
        # dominant move across the scene via Farneback optical flow on a few pairs
        import numpy as np
        step = max(1, (b - a) // 6)
        dxs, dys, zooms, moving = [], [], [], []
        for f in range(a, b - step, step):
            flow = cv2.calcOpticalFlowFarneback(frames_gray[f], frames_gray[f + step],
                                                None, 0.5, 3, 15, 3, 5, 1.2, 0)
            fx, fy = flow[..., 0], flow[..., 1]
            mask = np.hypot(fx, fy) > 0.3                # the pixels actually moving
            moving.append(float(mask.mean()))
            if mask.sum() > 40:
                dxs.append(float(fx[mask].mean())); dys.append(float(fy[mask].mean()))
                # zoom = flow diverging from centre: right edge moves right & left edge moves left
                # (and bottom down, top up). Averaged, robust to content.
                zx = float(fx[:, 80:].mean() - fx[:, :80].mean())
                zy = float(fy[45:, :].mean() - fy[:45, :].mean())
                zooms.append((zx + zy) / 2)
        mdx = np.mean(dxs or [0]); mdy = np.mean(dys or [0])
        zoom = np.mean(zooms or [0]); frac = np.mean(moving or [0])
        mag = (mdx ** 2 + mdy ** 2) ** 0.5
        # NOTE: these are HINTS from downscaled optical flow — direction is reliable,
        # pan-vs-zoom is approximate. Labels use camera convention (camera pans right =
        # content flows left), so dx/dy below are inverted for full-frame (camera) moves.
        if frac < 0.01:
            kind = "static"
        elif abs(zoom) > 0.15 and abs(zoom) > mag:
            kind = "zoom in" if zoom > 0 else "zoom out"
        elif mag > 0.3 and frac > 0.4:                   # whole frame moves → camera
            kind = ("camera pans " + ("right" if mdx < 0 else "left")) if abs(mdx) > abs(mdy) \
                else ("camera tilts " + ("up" if mdy > 0 else "down"))
        elif mag > 0.3:                                  # localized → subject
            kind = ("subject moving " + ("right" if mdx > 0 else "left")) if abs(mdx) > abs(mdy) \
                else ("subject moving " + ("down" if mdy > 0 else "up"))
        else:
            kind = "subtle motion" if frac > 0.02 else "static"
        return {"motion_hint": kind, "moving_fraction": round(float(frac), 3),
                "flow_dx": round(float(mdx), 3), "flow_dy": round(float(mdy), 3),
                "zoom_score": round(float(zoom), 3)}

    out_scenes = []
    for a, b in scenes:
        m = motion_of(a, b)
        out_scenes.append({"start_s": round(a / fps, 3), "end_s": round(b / fps, 3),
                           "frames": [a, b], **m})
    return {
        "source": os.path.basename(path), "type": "video",
        "fps": round(fps, 3), "duration": round(total / fps, 3), "size": [W, H],
        "scene_cuts_s": [round(c / fps, 3) for c in bounds[1:-1]],
        "scenes": out_scenes,
        "notes": "Recovered motion from pixels — rebuild timing/cuts/moves in av-editor (Remotion) "
                 "or capcut-handoff. Source vector layers are not recoverable from flattened video.",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default="motion-spec.json")
    ap.add_argument("--scene-thresh", type=float, default=0.22, help="cut sensitivity (lower = more cuts)")
    a = ap.parse_args()
    ext = os.path.splitext(a.input)[1].lower()

    spec = None
    if ext == ".json":
        spec = do_lottie(a.input)
        if spec is None:
            sys.exit("JSON is not a Lottie animation (no v/ip/op/fr).")
    elif ext in (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".gif", ".webp", ".apng"):
        spec = do_video(a.input, a.scene_thresh)
    else:
        sys.exit(f"Unsupported type '{ext}'. Video/GIF or Lottie JSON. "
                 "For .aep export to Lottie/video first; for SVG/CSS, read the keyframes directly.")

    json.dump(spec, open(a.out, "w"), indent=2)
    n = len(spec.get("scenes", spec.get("layers", [])))
    print(f"{a.out}: {spec['type']}, {spec.get('duration')}s @ {spec.get('fps')}fps, "
          f"{n} {'scenes' if spec['type']=='video' else 'layers'}")


if __name__ == "__main__":
    main()
