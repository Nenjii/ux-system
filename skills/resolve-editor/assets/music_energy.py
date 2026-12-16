#!/usr/bin/env python3
"""
music_energy — find the musical PEAKS in a track (downbeats + energy hits) and
propose speed-ramp / impact-cut points. Companion to beat_markers.py.

beat_markers gives you every beat (a grid to snap cuts to). This gives you the few
moments that actually hit — the drop, the swell, the accent — so you can place a
speed ramp or a hard cut ON the impact, the way a cinematic edit does.

  pip install librosa
  python music_energy.py song.wav --fps 30 --out energy.csv --json energy.json
  python music_energy.py song.wav --peaks 12            # keep the 12 strongest hits
  python music_energy.py song.wav --ramp 0.4            # ramp window = 0.4s each side

CSV: index,seconds,frame,strength,kind   (kind = downbeat | peak; strength 0..1)
JSON (--json): tempo, duration, fps, downbeats[], peaks[{seconds,strength}],
               ramps[{center_s,in_s,out_s}]  — drop-in for a speed-ramp pass.
Works on audio or video (the audio track is analyzed).
"""
import argparse, csv, json, sys


def analyze(path, fps, n_peaks, ramp_s):
    import librosa, numpy as np
    y, sr = librosa.load(path, mono=True)
    dur = float(len(y) / sr)
    hop = 512

    # onset novelty + short-time energy; combine into one "something happens here" curve
    oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    n = min(len(oenv), len(rms))
    oenv, rms = oenv[:n], rms[:n]
    def norm(a):
        a = np.asarray(a, dtype=float)
        rng = a.max() - a.min()
        return (a - a.min()) / rng if rng > 1e-9 else np.zeros_like(a)
    novelty = 0.8 * norm(oenv) + 0.2 * norm(np.gradient(rms).clip(min=0))
    novelty = norm(novelty)
    t_frames = librosa.frames_to_time(np.arange(n), sr=sr, hop_length=hop)

    # tempo + beats → downbeats (every 4th beat, matching beat_markers' convention)
    tempo, beat_f = librosa.beat.beat_track(onset_envelope=oenv, sr=sr,
                                            hop_length=hop, units="frames")
    beat_t = librosa.frames_to_time(beat_f, sr=sr, hop_length=hop)
    downbeats = [float(t) for i, t in enumerate(beat_t) if i % 4 == 0]

    # pick peaks in the novelty curve, spaced so they don't bunch
    spacing = max(1, int((60.0 / max(float(np.atleast_1d(tempo)[0]), 1.0)) * sr / hop))  # ~1 beat apart
    half = max(1, spacing // 2)
    pk = librosa.util.peak_pick(novelty, pre_max=half, post_max=half,
                                pre_avg=spacing, post_avg=spacing,
                                delta=0.08, wait=half)
    peaks = sorted(([float(t_frames[i]), float(novelty[i])] for i in pk),
                   key=lambda r: r[1], reverse=True)[:n_peaks]
    peaks.sort(key=lambda r: r[0])

    ramps = [{"center_s": round(s, 3),
              "in_s": round(max(0.0, s - ramp_s), 3),
              "out_s": round(min(dur, s + ramp_s), 3)} for s, _ in peaks]

    rows = []
    seen = set()
    for s in downbeats:
        rows.append({"index": len(rows), "seconds": round(s, 3),
                     "frame": int(round(s * fps)), "strength": 1.0, "kind": "downbeat"})
    for s, v in peaks:
        rows.append({"index": len(rows), "seconds": round(s, 3),
                     "frame": int(round(s * fps)), "strength": round(v, 3), "kind": "peak"})
    rows.sort(key=lambda r: (r["seconds"], r["kind"]))

    summary = {"tempo": round(float(np.atleast_1d(tempo)[0]), 1), "duration": round(dur, 3),
               "fps": fps, "downbeats": [round(s, 3) for s in downbeats],
               "peaks": [{"seconds": round(s, 3), "strength": round(v, 3)} for s, v in peaks],
               "ramps": ramps}
    return rows, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--out", default="energy.csv")
    ap.add_argument("--json", default=None, help="also write a JSON ramp plan here")
    ap.add_argument("--peaks", type=int, default=10, help="keep the N strongest hits")
    ap.add_argument("--ramp", type=float, default=0.33, help="ramp half-window (s) around each peak")
    a = ap.parse_args()
    try:
        rows, summary = analyze(a.audio, a.fps, a.peaks, a.ramp)
    except ImportError:
        sys.exit("librosa not installed. `pip install librosa`.")
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["index", "seconds", "frame", "strength", "kind"])
        w.writeheader(); w.writerows(rows)
    if a.json:
        json.dump(summary, open(a.json, "w"), indent=2)
    print(f"{a.out}: {len(summary['downbeats'])} downbeats + {len(summary['peaks'])} peaks "
          f"@ ~{summary['tempo']:.0f} BPM, {summary['duration']:.1f}s"
          + (f"  → {a.json}" if a.json else ""))


if __name__ == "__main__":
    main()
