#!/usr/bin/env python3
"""
TWP motion-track — track a point/object through a clip and emit track.json for Remotion.

Lightweight, no-GPU object tracking (OpenCV CSRT). For hard tracks (occlusion, fast
motion, long clips) use CoTracker3 instead — see the notes in av-editor/SKILL.md.

  pip install opencv-python-headless numpy
  python motion-track.py input.mp4 --bbox X,Y,W,H [--out track.json] [--every N]

The output track.json is read by a Remotion layer to pin text/graphics to the moving
point. Positions are given both in pixels and normalized 0..1 (resolution-independent),
so the overlay follows the subject even if you re-scale the composition.
"""
import argparse, json, sys
import cv2

def make_tracker():
    # OpenCV 5.x promoted CSRT to the main namespace; 4.x keeps it under legacy.
    for ctor in ("TrackerCSRT_create", "legacy.TrackerCSRT_create"):
        obj = cv2
        try:
            for part in ctor.split("."):
                obj = getattr(obj, part)
            return obj()
        except AttributeError:
            continue
    sys.exit("No CSRT tracker in this OpenCV build; install opencv-contrib-python.")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--bbox", required=True, help="initial box as X,Y,W,H in pixels")
    ap.add_argument("--out", default="track.json")
    ap.add_argument("--every", type=int, default=1, help="sample every Nth frame")
    a = ap.parse_args()

    cap = cv2.VideoCapture(a.video)
    if not cap.isOpened():
        sys.exit(f"Cannot open {a.video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    ok, frame = cap.read()
    if not ok:
        sys.exit("Empty video")
    x, y, w, h = (int(v) for v in a.bbox.split(","))
    tracker = make_tracker()
    tracker.init(frame, (x, y, w, h))

    keyframes, idx = [], 0
    while True:
        if idx > 0:
            ok, frame = cap.read()
            if not ok:
                break
        if idx % a.every == 0:
            ok2, box = (True, (x, y, w, h)) if idx == 0 else tracker.update(frame)
            if ok2:
                bx, by, bw, bh = box
                cx, cy = bx + bw / 2, by + bh / 2
                keyframes.append({
                    "frame": idx,
                    "x": round(cx, 2), "y": round(cy, 2),
                    "nx": round(cx / W, 5), "ny": round(cy / H, 5),
                    "lost": False,
                })
            else:
                keyframes.append({"frame": idx, "lost": True})
        idx += 1

    cap.release()
    out = {"fps": round(fps, 3), "width": W, "height": H,
           "frames": idx, "track": keyframes}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
    tracked = sum(1 for k in keyframes if not k.get("lost"))
    print(f"{a.out}: {tracked}/{len(keyframes)} samples tracked over {idx} frames @ {fps:.0f}fps ({W}x{H})")

if __name__ == "__main__":
    main()
