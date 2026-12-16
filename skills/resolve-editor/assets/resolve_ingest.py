#!/usr/bin/env python3
"""
resolve_ingest — import a footage folder into Resolve, bin it, and lay a first assembly.

Run with Resolve open (see SKILL.md for the scripting-env setup). This does the tedious
ingest + rough lay-down; YOU make the real cuts afterward.

  python resolve_ingest.py "/path/to/CARD_01"  [--bin "Ceremony"]  [--timeline "Assembly"]
"""
import argparse, sys

try:
    import DaVinciResolveScript as dvr
except ImportError:
    sys.exit("DaVinciResolveScript not found — set the scripting env vars (see SKILL.md).")

ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("--bin", default=None)
ap.add_argument("--timeline", default="Assembly")
a = ap.parse_args()

resolve = dvr.scriptapp("Resolve")
pm = resolve.GetProjectManager()
proj = pm.GetCurrentProject() or pm.CreateProject("Event Edit")
mp = proj.GetMediaPool()
ms = resolve.GetMediaStorage()

# optional: create/select a bin so cards stay organized
root = mp.GetRootFolder()
if a.bin:
    target = next((f for f in root.GetSubFolderList() if f.GetName() == a.bin), None) \
        or mp.AddSubFolder(root, a.bin)
    mp.SetCurrentFolder(target)

items = ms.AddItemListToMediaPool(a.folder) or []
print(f"Imported {len(items)} clips from {a.folder}")

if items:
    tl = mp.CreateTimelineFromClips(a.timeline, items)
    print(f"Timeline '{tl.GetName()}' created with the imported clips." if tl
          else "Clips imported; create a timeline in Resolve.")
