#!/usr/bin/env python3
"""
beat_markers — detect the beats in a music track and emit cut markers.

For cut-to-music event edits: run this on the song, then drop the markers on your
DaVinci Resolve timeline (resolve_markers.py) or read the beats into CapCut. You still
make the creative cuts — this just puts a marker on every beat so your cuts snap.

  pip install librosa          # robust; OR: pip install aubio  (lighter, see --engine)
  python beat_markers.py song.wav --fps 30 --out beats.csv
  python beat_markers.py song.wav --every 4         # downbeats only (every 4th beat)

Outputs a CSV: index,seconds,frame,strong  (strong=1 on downbeats).
Works on audio or video files (the audio track is analyzed).
"""
import argparse, csv, sys


def beats_librosa(path, start_bpm=None):
    import librosa, numpy as np
    y, sr = librosa.load(path, mono=True)          # decodes via soundfile/ffmpeg
    oenv = librosa.onset.onset_strength(y=y, sr=sr)
    kw = {"onset_envelope": oenv, "sr": sr, "units": "frames"}
    if start_bpm:
        kw["start_bpm"] = start_bpm
    tempo, frames = librosa.beat.beat_track(**kw)
    times = list(librosa.frames_to_time(frames, sr=sr))
    if len(times) < 2:                              # fallback: sparse/percussive material
        times = list(librosa.onset.onset_detect(y=y, sr=sr, units="time"))
        tempo = librosa.feature.tempo(onset_envelope=oenv, sr=sr)
    return float(np.atleast_1d(tempo)[0]), times


def beats_aubio(path):
    import aubio, numpy as np
    win, hop = 1024, 512
    src = aubio.source(path, 0, hop)
    sr = src.samplerate
    tracker = aubio.tempo("default", win, hop, sr)
    times = []
    total = 0
    while True:
        samples, read = src()
        if tracker(samples):
            times.append(tracker.get_last_s())
        total += read
        if read < hop:
            break
    tempo = 60.0 / np.median(np.diff(times)) if len(times) > 1 else 0.0
    return float(tempo), times


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--out", default="beats.csv")
    ap.add_argument("--every", type=int, default=1, help="keep every Nth beat (4 = downbeats)")
    ap.add_argument("--engine", choices=["librosa", "aubio"], default="librosa")
    ap.add_argument("--bpm", type=float, default=None, help="tempo hint (improves lock)")
    a = ap.parse_args()

    try:
        tempo, times = (beats_librosa(a.audio, a.bpm) if a.engine == "librosa"
                        else beats_aubio(a.audio))
    except ImportError:
        other = "aubio" if a.engine == "librosa" else "librosa"
        sys.exit(f"{a.engine} not installed. `pip install {a.engine}` (or use --engine {other}).")

    rows = []
    for i, t in enumerate(times):
        if i % a.every != 0:
            continue
        rows.append({"index": i, "seconds": round(t, 3),
                     "frame": int(round(t * a.fps)), "strong": 1 if i % 4 == 0 else 0})
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["index", "seconds", "frame", "strong"])
        w.writeheader()
        w.writerows(rows)
    print(f"{a.out}: {len(rows)} markers @ ~{tempo:.1f} BPM, {a.fps:.0f}fps "
          f"(from {len(times)} beats, every {a.every})")


if __name__ == "__main__":
    main()
