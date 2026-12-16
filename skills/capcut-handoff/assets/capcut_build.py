#!/usr/bin/env python3
"""
capcut_build — build a FULL CapCut event edit from a JSON spec, for you to finish by hand.

Covers the real wedding/birthday/cinematic/reel workflow: beat-synced cuts, per-clip trim +
slow-mo, transitions, intro animations, Ken Burns on stills, a music track with fades, opening/
closing billboards with text animations, lower-thirds (names/roles), and SRT captions. Claude
authors the spec; you open the draft in CapCut and do the creative finishing.

  pip install pycapcut
  python capcut_build.py edit.json

See edit.example.json for the full schema. Writes ./draft_content.json, or saves straight into
CapCut (set "draft_folder" in the spec).

UNOFFICIAL: pycapcut writes CapCut's draft schema, which changes between CapCut versions. If a
draft won't open, update pycapcut (or CapCut) and rebuild. It's a scaffold, never the creative cut.
"""
import argparse, csv, json, os, sys

try:
    import pycapcut as cc
except ImportError:
    sys.exit("pycapcut not installed — `pip install pycapcut`.")


def us_to_s(v):
    return (v or 0) / 1_000_000


def enum_or_none(cls, name):
    return getattr(cls, name) if name and hasattr(cls, name) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?", help="edit.json spec (see edit.example.json)")
    ap.add_argument("--list", action="store_true",
                    help="print the effect names valid for THIS CapCut/pycapcut version, then exit")
    a = ap.parse_args()

    if a.list:
        for cls, label in [(cc.TransitionType, "transitions"), (cc.IntroType, "clip intros"),
                           (cc.TextIntro, "text intros"), (cc.TextOutro, "text outros"),
                           (cc.FilterType, "filters/LUTs")]:
            names = sorted(n for n in dir(cls) if not n.startswith("_") and n.isascii())
            print(f"\n# {label} ({len(names)} english; names are version-specific):")
            print(", ".join(names))
        return
    if not a.spec:
        sys.exit("give an edit.json spec, or --list to see valid effect names.")
    spec = json.load(open(a.spec))

    W, H = (1080, 1920) if spec.get("size") == "reel" else (1920, 1080)
    fps = int(spec.get("fps", 30))
    name = spec.get("name", "Event Edit")

    draft_folder = spec.get("draft_folder")
    if draft_folder:
        script = cc.DraftFolder(os.path.expanduser(draft_folder)).create_draft(
            name, W, H, fps=fps, allow_replace=True)
    else:
        script = cc.ScriptFile(W, H, fps)

    # tracks (named + layered): base video, overlay titles, lower-thirds, music
    script.add_track(cc.TrackType.video, "main")
    script.add_track(cc.TrackType.text, "titles", relative_index=2)
    script.add_track(cc.TrackType.text, "titles_sub", relative_index=3)
    script.add_track(cc.TrackType.text, "lowerthirds", relative_index=1)
    script.add_track(cc.TrackType.audio, "music")

    # optional beat grid → clip durations snap to the song
    beat_times = None
    bc = spec.get("beat_cut")
    if bc and os.path.exists(bc.get("beats_csv", "")):
        with open(bc["beats_csv"]) as f:
            rows = [float(r["seconds"]) for r in csv.DictReader(f)]
        every = int(bc.get("every", 1))
        beat_times = rows[::every]

    # ---- clips on the main video track ----
    t = 0.0
    clips = spec.get("clips", [])
    for i, c in enumerate(clips):
        path = c["path"]
        if not os.path.exists(path):
            print(f"skip (missing): {path}"); continue
        mat = cc.VideoMaterial(path)
        script.add_material(mat)
        mat_dur = us_to_s(getattr(mat, "duration", 0)) or 3.0
        speed = float(c.get("speed", 1.0))
        src_in = min(float(c.get("in", 0.0)), max(0.0, mat_dur - 0.3))
        # target duration: from beat grid if given, else explicit dur, else remaining material
        if beat_times and i + 1 < len(beat_times):
            dur = max(0.3, beat_times[i + 1] - beat_times[i])
        else:
            dur = float(c.get("dur", (mat_dur - src_in) / speed))
        # clamp the source range so [in, in + dur*speed] never exceeds the clip
        src_dur = dur * speed
        if src_in + src_dur > mat_dur:
            src_dur = max(0.1, mat_dur - src_in)
            dur = src_dur / speed
        seg = cc.VideoSegment(
            mat, cc.trange(f"{t}s", f"{round(dur,3)}s"),
            source_timerange=cc.trange(f"{round(src_in,3)}s", f"{round(src_dur,3)}s"),
            speed=speed if speed != 1.0 else None,
        )
        if c.get("transition"):
            tt = enum_or_none(cc.TransitionType, c["transition"])
            if tt: seg.add_transition(tt)
        if c.get("intro"):
            it = enum_or_none(cc.IntroType, c["intro"])
            if it: seg.add_animation(it)
        if c.get("filter"):
            ft = enum_or_none(cc.FilterType, c["filter"])
            if ft: seg.add_filter(ft, float(c.get("filter_intensity", 100)))
        if c.get("kenburns"):  # slow push-in on stills
            seg.add_keyframe(cc.KeyframeProperty.uniform_scale, "0s", 1.0)
            seg.add_keyframe(cc.KeyframeProperty.uniform_scale, f"{dur}s", 1.12)
        script.add_segment(seg, "main")
        t += dur
    total = t if t > 0 else 1.0

    # ---- music ----
    m = spec.get("music")
    if m and os.path.exists(m.get("path", "")):
        amat = cc.AudioMaterial(m["path"])
        script.add_material(amat)
        amat_dur = us_to_s(getattr(amat, "duration", 0)) or total
        m_in = float(m.get("in", 0.0))
        m_dur = round(min(total, max(0.1, amat_dur - m_in)), 3)  # don't exceed the song
        aseg = cc.AudioSegment(amat, cc.trange("0s", f"{m_dur}s"),
                               source_timerange=cc.trange(f"{m_in}s", f"{m_dur}s"),
                               volume=float(m.get("volume", 1.0)))
        aseg.add_fade(f"{m.get('fade_in',0.3)}s", f"{m.get('fade_out',1.0)}s")
        script.add_segment(aseg, "music")

    style_big = cc.TextStyle(size=18, bold=True, color=(1, 1, 1), align=1)
    style_sub = cc.TextStyle(size=9, color=(1, 1, 1), align=1, alpha=0.9)

    def title(block, start, dur, track):
        seg = cc.TextSegment(block["text"], cc.trange(f"{start}s", f"{dur}s"), style=style_big)
        if block.get("intro"):
            ti = enum_or_none(cc.TextIntro, block["intro"])
            if ti: seg.add_animation(ti)
        if block.get("outro"):
            to = enum_or_none(cc.TextOutro, block["outro"])
            if to: seg.add_animation(to)
        script.add_segment(seg, track)
        if block.get("sub"):
            sub = cc.TextSegment(block["sub"], cc.trange(f"{start}s", f"{dur}s"), style=style_sub)
            script.add_segment(sub, "titles_sub")

    # ---- OBB / CBB (non-overlapping) ----
    obb_dur = min(3.0, total / 2)
    if spec.get("obb"):
        title(spec["obb"], 0, obb_dur, "titles")
    if spec.get("cbb"):
        start = max(obb_dur, total - 3.0)
        title(spec["cbb"], start, max(0.5, total - start), "titles")

    # ---- lower-thirds (names/roles) ----
    for lt in sorted(spec.get("lower_thirds", []), key=lambda x: x["at"]):
        seg = cc.TextSegment(lt["text"], cc.trange(f"{lt['at']}s", f"{lt.get('dur',3.0)}s"),
                             style=cc.TextStyle(size=10, color=(1, 1, 1), align=0))
        seg.add_animation(enum_or_none(cc.TextIntro, "Wiping_In") or list(
            x for x in dir(cc.TextIntro) if not x.startswith("_"))[0])
        script.add_segment(seg, "lowerthirds")

    # ---- captions from an SRT (Whisper → av-production) ----
    srt = spec.get("captions_srt")
    if srt and os.path.exists(srt):
        script.import_srt(srt, "captions",
                          text_style=cc.TextStyle(size=10, color=(1, 1, 1), align=1))

    if draft_folder:
        script.save()
        print(f"Saved draft '{name}' to CapCut ({W}x{H}, {total:.1f}s). Open CapCut — it's in your projects.")
    else:
        script.dump("draft_content.json")
        print(f"Wrote draft_content.json ({W}x{H}, {total:.1f}s). Copy it into a CapCut draft folder, then open CapCut.")


if __name__ == "__main__":
    main()
