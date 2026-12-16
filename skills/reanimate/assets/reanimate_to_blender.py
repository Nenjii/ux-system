#!/usr/bin/env python3
"""
reanimate_to_blender — turn a reanimate motion spec into a Blender scene (bpy).

Replays the recovered motion as Blender keyframes so you edit it in 3D:
  • camera move  — per-scene pan/tilt/zoom → camera location + lens keyframes
  • 3D title/OBB — a 3D text object with a scale/position intro (names + date)
  • object path  — track.json → a 3D object keyframed along the tracked path

Run with Blender (this needs bpy — it can't run in a plain Python; run on your Mac):
  blender --background --python reanimate_to_blender.py -- motion-spec.json [track.json] [--title "Nen & Rhea"]
  # or open Blender → Scripting tab → run, editing ARGS below.

PRECISE CAMERA (match-move): for a real 3D camera locked to the shot, use Blender's built-in
tracker instead of the pan/zoom hint — Movie Clip Editor → set the footage → Track Markers →
Solve Camera Motion → "Setup Tracking Scene". reanimate's spec is the fast first-pass/sanity check;
Blender's solver is the accurate 3D camera. This script sets up the clip + a hint camera to start from.
"""
import json
import sys

try:
    import bpy
except ImportError:
    sys.exit("This script must be run inside Blender:  blender --background --python reanimate_to_blender.py -- spec.json")


def get_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    spec_path = argv[0] if argv else "motion-spec.json"
    track_path = next((a for a in argv[1:] if a.endswith(".json")), None)
    title = "Reanimated"
    if "--title" in argv:
        title = argv[argv.index("--title") + 1]
    footage = next((a for a in argv if a.lower().endswith((".mp4", ".mov", ".webm", ".gif"))), None)
    return spec_path, track_path, title, footage


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()


def main():
    spec_path, track_path, title, footage = get_args()
    spec = json.load(open(spec_path))
    fps = int(round(spec.get("fps", 30)))
    dur = float(spec.get("duration", 5))
    W, H = (spec.get("size") or [1920, 1080])[:2]
    aspect = (W / H) if H else 16 / 9

    scene = bpy.context.scene
    scene.render.fps = fps
    scene.render.resolution_x, scene.render.resolution_y = int(W), int(H)
    scene.frame_start = 1
    scene.frame_end = max(2, int(dur * fps))
    scene.render.film_transparent = True  # alpha out, for compositing in Remotion/CapCut
    clear_scene()

    def f_at(seconds):
        return max(1, int(round(seconds * fps)) + 1)

    # ---- CAMERA: keyframe pan/tilt/zoom hints per scene ----
    cam_data = bpy.data.cameras.new("ReanimCam")
    cam = bpy.data.objects.new("ReanimCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (0.0, -6.0, 0.0)
    cam.rotation_euler = (1.5708, 0.0, 0.0)  # look along +Y
    pan_x = tilt_z = 0.0
    for sc in spec.get("scenes", []):
        fs, fe = f_at(sc.get("start_s", 0)), f_at(sc.get("end_s", dur))
        cam.location.x = pan_x
        cam.location.z = tilt_z
        cam.keyframe_insert("location", frame=fs)
        cam_data.keyframe_insert("lens", frame=fs)
        hint = sc.get("motion_hint", "static")
        if "pans right" in hint: pan_x += 1.5
        elif "pans left" in hint: pan_x -= 1.5
        elif "tilts up" in hint: tilt_z += 1.0
        elif "tilts down" in hint: tilt_z -= 1.0
        if "zoom in" in hint: cam_data.lens *= 1.3
        elif "zoom out" in hint: cam_data.lens /= 1.3
        cam.location.x = pan_x
        cam.location.z = tilt_z
        cam.keyframe_insert("location", frame=fe)
        cam_data.keyframe_insert("lens", frame=fe)

    # ---- 3D TITLE / OBB: a text object with a quick scale intro ----
    tdata = bpy.data.curves.new(name="OBB", type="FONT")
    tdata.body = title
    tdata.align_x = "CENTER"
    tobj = bpy.data.objects.new("OBB", tdata)
    scene.collection.objects.link(tobj)
    tobj.location = (0.0, 0.0, 0.0)
    for frame, s in ((1, 0.0), (f_at(0.5), 1.0)):   # ease-in scale over ~0.5s
        tobj.scale = (s, s, s)
        tobj.keyframe_insert("scale", frame=frame)

    # ---- OBJECT PATH: keyframe a marker along track.json ----
    if track_path:
        tr = json.load(open(track_path))
        pts = [k for k in tr.get("track", []) if not k.get("lost")]
        if pts:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2)
            obj = bpy.context.active_object
            obj.name = "TrackedObject"
            for k in pts:
                nx, ny = k.get("nx", 0.5), k.get("ny", 0.5)
                obj.location = ((nx - 0.5) * aspect * 4.0, 0.0, (0.5 - ny) * 4.0)
                obj.keyframe_insert("location", frame=f_at(k["frame"] / fps))

    # ---- FOOTAGE: load as a movie clip for the native camera tracker ----
    if footage:
        try:
            clip = bpy.data.movieclips.load(footage)
            print(f"Loaded clip {clip.name} — open the Movie Clip Editor to track + solve the camera.")
        except Exception as e:
            print(f"Could not load footage: {e}")

    out = (spec_path.rsplit(".", 1)[0]) + ".blend"
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"Saved {out}: {scene.frame_end} frames @ {fps}fps, "
          f"{len(spec.get('scenes', []))} camera moves, title '{title}'"
          f"{', tracked object' if track_path else ''}. Render alpha PNGs/ProRes → composite in Remotion.")


if __name__ == "__main__":
    main()
