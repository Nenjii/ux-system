#!/usr/bin/env python3
"""
notes_from_transcript — turn a meeting SRT (from captions.sh) into a clean, speaker-tagged
transcript plus a notes scaffold Claude fills in.

  python notes_from_transcript.py meeting.srt
  python notes_from_transcript.py meeting.srt --transcript transcript.md --notes notes.md --gap 8

Reads SRT (plain, or WhisperX-diarized where a cue starts with "[SPEAKER_00]:" / "SPEAKER_00:").
Merges consecutive cues from the same speaker into paragraphs, marks a break on long pauses,
and writes:
  • transcript.md — readable "[MM:SS] **Speaker:** …" with pause dividers.
  • notes.md      — the meeting-notes template, pre-filled with participants + duration + a
                    timeline of section starts; the TL;DR / decisions / action items are left for
                    Claude (or you) to write FROM the transcript. This script does not summarize.
"""
import argparse, os, re, sys

TS = re.compile(r"(\d\d):(\d\d):(\d\d)[,.](\d\d\d)\s*-->\s*(\d\d):(\d\d):(\d\d)[,.](\d\d\d)")
SPK = re.compile(r"^\s*\[?(SPEAKER_\d+)\]?\s*:?\s*", re.I)


def parse_srt(text):
    cues = []
    block = []
    for line in text.splitlines() + [""]:
        if line.strip() == "":
            if block:
                cues.append(block); block = []
        else:
            block.append(line)
    out = []
    for b in cues:
        ts_line = next((l for l in b if TS.search(l)), None)
        if not ts_line:
            continue
        m = TS.search(ts_line)
        start = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
        end = int(m[5]) * 3600 + int(m[6]) * 60 + int(m[7]) + int(m[8]) / 1000
        idx = b.index(ts_line)
        body = " ".join(l.strip() for l in b[idx + 1:] if l.strip())
        body = re.sub(r"</?u>|</?font[^>]*>", "", body)  # strip whisperx word-highlight tags
        if not body:
            continue
        spk = None
        ms = SPK.match(body)
        if ms:
            spk = ms.group(1).upper()
            body = body[ms.end():].strip()
        out.append({"start": start, "end": end, "speaker": spk, "text": body})
    return out


def hms(t):
    t = int(round(t)); h, m, s = t // 3600, t % 3600 // 60, t % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def build(cues, gap):
    # merge into paragraphs: same speaker and < gap pause stays one paragraph
    paras, cur = [], None
    for c in cues:
        brk = cur is None or c["speaker"] != cur["speaker"] or (c["start"] - cur["end"]) > gap
        if brk:
            if cur:
                paras.append(cur)
            cur = {"start": c["start"], "end": c["end"], "speaker": c["speaker"], "text": c["text"],
                   "pause_before": (cur is not None and (c["start"] - cur["end"]) > gap)}
        else:
            cur["text"] += " " + c["text"]; cur["end"] = c["end"]
    if cur:
        paras.append(cur)
    return paras


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("srt")
    ap.add_argument("--transcript", default="transcript.md")
    ap.add_argument("--notes", default="notes.md")
    ap.add_argument("--gap", type=float, default=8.0, help="pause (s) that starts a new section")
    ap.add_argument("--title", default="Meeting notes")
    a = ap.parse_args()
    if not os.path.exists(a.srt):
        sys.exit(f"no such file: {a.srt}")
    cues = parse_srt(open(a.srt, encoding="utf-8", errors="replace").read())
    if not cues:
        sys.exit("no cues parsed — is this an SRT from captions.sh?")
    paras = build(cues, a.gap)
    speakers = [s for s in dict.fromkeys(p["speaker"] for p in paras) if s]
    duration = max(c["end"] for c in cues)

    # transcript.md
    with open(a.transcript, "w", encoding="utf-8") as f:
        f.write(f"# {a.title} — transcript\n\n")
        for p in paras:
            if p.get("pause_before"):
                f.write("\n---\n\n")
            who = f"**{p['speaker']}:** " if p["speaker"] else ""
            f.write(f"`[{hms(p['start'])}]` {who}{p['text']}\n\n")

    # notes.md scaffold (Claude fills the analysis sections)
    sec_starts = [paras[0]["start"]] + [p["start"] for p in paras[1:] if p.get("pause_before")]
    with open(a.notes, "w", encoding="utf-8") as f:
        f.write(f"# {a.title}\n\n")
        f.write("- **Date:** _(fill)_\n- **Platform:** _(Meet / Zoom / Teams)_\n")
        f.write(f"- **Duration:** ~{hms(duration)}\n")
        if speakers:
            f.write("- **Speakers (relabel with real names):** " + ", ".join(speakers) + "\n")
        f.write("\n## TL;DR\n_(Claude: 2–4 sentences — what the meeting was about and what came out of it.)_\n")
        f.write("\n## Key decisions\n- _(decision — who / when)_\n")
        f.write("\n## Action items\n- [ ] _(task)_ — **owner** — _due_\n")
        f.write("\n## Open questions / follow-ups\n- _(question still open)_\n")
        f.write("\n## Notable points\n- _(context, numbers, quotes worth keeping)_\n")
        f.write("\n## Timeline\n")
        for s in sec_starts:
            f.write(f"- `[{hms(s)}]` _(topic)_\n")
        f.write("\n> Written from the audio transcript (not the platform captions). "
                "Relabel SPEAKER_xx with real names.\n")

    print(f"{a.transcript}: {len(paras)} paragraphs, {len(cues)} cues, "
          f"{len(speakers) or '?'} speakers, ~{hms(duration)}")
    print(f"{a.notes}: scaffold ready — Claude fills TL;DR / decisions / actions from the transcript")


if __name__ == "__main__":
    main()
