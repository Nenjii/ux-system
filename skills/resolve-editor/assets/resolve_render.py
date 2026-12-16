#!/usr/bin/env python3
"""
resolve_render — queue and render the current timeline with a preset.

Run with Resolve open and the finished timeline active (see SKILL.md).

  python resolve_render.py ~/Movies/out "wedding_film"  [--preset "YouTube 1080p"]
  python resolve_render.py ~/Movies/out "reel" --preset "Vertical 1080x1920"
"""
import argparse, os, sys

try:
    import DaVinciResolveScript as dvr
except ImportError:
    sys.exit("DaVinciResolveScript not found — set the scripting env vars (see SKILL.md).")

ap = argparse.ArgumentParser()
ap.add_argument("out_dir")
ap.add_argument("name")
ap.add_argument("--preset", default="YouTube 1080p")
a = ap.parse_args()

resolve = dvr.scriptapp("Resolve")
proj = resolve.GetProjectManager().GetCurrentProject()
if not proj or not proj.GetCurrentTimeline():
    sys.exit("Open the finished timeline in Resolve first.")

out = os.path.expanduser(a.out_dir)
os.makedirs(out, exist_ok=True)
if not proj.LoadRenderPreset(a.preset):
    print(f"Preset '{a.preset}' not found — using current render settings.")
proj.SetRenderSettings({"TargetDir": out, "CustomName": a.name})
proj.AddRenderJob()
proj.StartRendering()
print(f"Rendering '{proj.GetCurrentTimeline().GetName()}' → {out}/{a.name} ({a.preset}).")
