#!/usr/bin/env python3
"""
capcut_draft — lay down a CapCut draft (clips + opening/closing billboards) for you to
finish by hand in CapCut. Claude does the tedious structure; you do the creative edit.

  pip install pycapcut
  python capcut_draft.py --clips a.mp4 b.mp4 --obb "Nen & Rhea" --cbb "Thank you" \
      --name "Wedding Highlights" [--vertical] [--draft-folder "<CapCut draft dir>"]

Without --draft-folder it writes ./draft_content.json (copy it into a CapCut draft folder).
With --draft-folder it creates a named draft CapCut will list directly.

UNOFFICIAL: pycapcut writes CapCut's draft schema, which changes between CapCut versions —
if a draft won't open, update pycapcut (or the CapCut version) and regenerate. Not for the
creative cut; it's a scaffold you refine in CapCut.

CapCut draft folder (macOS, typical):
  ~/Movies/CapCut/User Data/Projects/com.lveditor.draft
"""
import argparse, os, sys

try:
    import pycapcut as cc
except ImportError:
    sys.exit("pycapcut not installed — `pip install pycapcut`.")


def us_to_s(v):  # CapCut durations are microseconds internally
    return (v or 0) / 1_000_000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clips", nargs="+", required=True)
    ap.add_argument("--obb", default=None, help="opening billboard text (names)")
    ap.add_argument("--cbb", default=None, help="closing billboard text")
    ap.add_argument("--name", default="Event Draft")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--vertical", action="store_true", help="1080x1920 reel instead of 1920x1080")
    ap.add_argument("--transition", default=None, help="TransitionType name between clips, e.g. Dissolve")
    ap.add_argument("--draft-folder", default=None)
    a = ap.parse_args()

    W, H = (1080, 1920) if a.vertical else (1920, 1080)

    if a.draft_folder:
        folder = cc.DraftFolder(a.draft_folder)
        script = folder.create_draft(a.name, W, H, fps=a.fps, allow_replace=True)
    else:
        script = cc.ScriptFile(W, H, a.fps)

    script.add_track(cc.TrackType.video)
    script.add_track(cc.TrackType.text)

    # lay clips end to end on the video track
    t = 0.0
    for path in a.clips:
        if not os.path.exists(path):
            print(f"skip (missing): {path}"); continue
        mat = cc.VideoMaterial(path)
        script.add_material(mat)
        dur = us_to_s(getattr(mat, "duration", 0)) or 3.0
        seg = cc.VideoSegment(mat, cc.trange(f"{t}s", f"{dur}s"))
        if a.transition and hasattr(cc.TransitionType, a.transition):
            seg.add_transition(getattr(cc.TransitionType, a.transition))
        script.add_segment(seg)
        t += dur
    total = t

    # opening + closing billboards on the text track — timed so they never overlap
    style = cc.TextStyle(size=18, color=(1, 1, 1))
    obb_dur = min(2.5, total / 2) if total else 2.5
    if a.obb:
        script.add_segment(cc.TextSegment(a.obb, cc.trange("0s", f"{obb_dur}s"), style=style))
    if a.cbb and total > 0:
        cbb_start = max(obb_dur, total - 2.5)
        cbb_dur = max(0.5, total - cbb_start)
        script.add_segment(cc.TextSegment(a.cbb, cc.trange(f"{cbb_start}s", f"{cbb_dur}s"), style=style))

    if a.draft_folder:
        script.save()
        print(f"Draft '{a.name}' saved — open CapCut and it's in your projects.")
    else:
        script.dump("draft_content.json")
        print("Wrote draft_content.json — copy it into a CapCut draft folder "
              "(see the path in this script's header), then open CapCut.")


if __name__ == "__main__":
    main()
