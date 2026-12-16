#!/usr/bin/env python3
"""
resolve_markers — drop beat markers from beats.csv onto the CURRENT Resolve timeline.

Run with Resolve open and a timeline active (see SKILL.md for the scripting-env setup).
Assumes the music starts at timeline frame 0; pass --offset <frames> if it starts later.

  python resolve_markers.py beats.csv --offset 0
"""
import argparse, csv, sys

try:
    import DaVinciResolveScript as dvr  # resolved via RESOLVE_SCRIPT_API/Modules on PYTHONPATH
except ImportError:
    sys.exit("DaVinciResolveScript not found — set the scripting env vars (see SKILL.md) "
             "and run with Resolve open.")

ap = argparse.ArgumentParser()
ap.add_argument("csv", nargs="?", default="beats.csv")
ap.add_argument("--offset", type=int, default=0, help="frames the music is offset into the timeline")
a = ap.parse_args()

resolve = dvr.scriptapp("Resolve")
proj = resolve.GetProjectManager().GetCurrentProject()
tl = proj.GetCurrentTimeline() if proj else None
if not tl:
    sys.exit("Open a timeline in Resolve first.")

added = 0
with open(a.csv) as f:
    for r in csv.DictReader(f):
        frame = int(r["frame"]) + a.offset      # marker frameId is relative to timeline start
        strong = r.get("strong") == "1"
        if tl.AddMarker(frame, "Yellow" if strong else "Blue",
                        "downbeat" if strong else "beat", "", 1):
            added += 1
print(f"Added {added} beat markers to '{tl.GetName()}'. Snap your cuts to them (press ↑/↓ to jump).")
