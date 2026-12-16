---
name: meeting-notes
description: Take structured notes from a Google Meet / Zoom / Teams meeting WITHOUT relying on the platform's live captions — capture the meeting audio at the OS level, transcribe it yourself (via av-production's captions.sh, with WhisperX speaker diarization for who-said-what), then turn the transcript into a clean notes doc (TL;DR, decisions, action items, open questions, timeline). Works for any meeting app because it records audio, not the caption feed. Ships record_meeting.sh (macOS capture), notes_from_transcript.py (transcript → notes scaffold), and a template. Pairs with av-production. Get participants' consent before recording.
---

# meeting-notes — notes from a meeting's audio, not its captions

Record the meeting's **sound**, transcribe it yourself, and write the notes from that. Because it
works off audio (not the platform's caption text), it's the same flow for Meet, Zoom, Teams, or a
plain phone call, and it isn't limited by whether live captions are on or in which language.

> **Consent first.** Tell participants you're recording for notes and get their OK before you start —
> especially for work or legal calls. This captures real people's voices. If anyone objects, don't record;
> take notes by hand or use the caption-paste fallback below.

## The pipeline
```
record_meeting.sh  →  captions.sh (--diarize)  →  notes_from_transcript.py  →  Claude writes the notes
   (audio)              (transcript.srt)            (transcript.md + notes.md)     (fills the scaffold)
```

### 1. Capture the audio — `assets/record_meeting.sh` (macOS)
macOS won't let an app record system output directly, so route it through a free virtual cable and
record that + your mic. One-time setup (in the script header too):
1. `brew install blackhole-2ch`
2. **Audio MIDI Setup** → **Aggregate Device** = BlackHole 2ch + your Mic → this is what you record.
3. **Multi-Output Device** = BlackHole 2ch + your Speakers → set as output so BlackHole gets the far
   side's audio *and* you still hear the call.
```bash
record_meeting.sh --list                                   # find the device
record_meeting.sh --device "Aggregate Device" --out mtg.wav
record_meeting.sh --device "Aggregate Device" --chunk 300 --out mtg.wav   # 5-min chunks (near-live)
```
**Simpler fallbacks:** Zoom's built-in **Record to this computer** gives you an `.m4a` directly (no
BlackHole needed) — feed that to step 2. Google Meet recording/transcript needs a paid Workspace tier.
Windows: VB-CABLE + `ffmpeg -f dshow`.

### 2. Transcribe — `av-production/captions.sh`
```bash
captions.sh mtg.wav --diarize --hf-token $WHISPERX_HF_TOKEN   # who-said-what (WhisperX)
captions.sh mtg.wav --lang en                                 # English only, faster (Parakeet)
captions.sh mtg.wav                                           # Taglish / mixed → Whisper
```
For speaker-attributed notes use `--diarize`. For a quick English standup, `--lang en` is fastest.
Output is an `.srt`.

### 3. Transcript → notes scaffold — `assets/notes_from_transcript.py`
```bash
python notes_from_transcript.py mtg.srt --title "CHR legal sync" --gap 8
```
Writes **transcript.md** (clean `[MM:SS] **Speaker:** …`, merged by speaker, pause dividers) and
**notes.md** (the template, pre-filled with participants + duration + a timeline of section starts).
It does **not** summarize — that's the next step.

### 4. Claude writes the notes
Read `transcript.md` and fill `notes.md`: a tight **TL;DR**, **key decisions** (with who/when),
**action items** (`- [ ] task — owner — due`), **open questions**, **notable points**, and topic
labels on the **timeline**. Relabel `SPEAKER_00/01` with real names from context. Keep it faithful to
what was said — don't invent decisions or owners. Deliver the finished `notes.md` (and the transcript if
they want it).

## Near-live mode
Use `--chunk 300` so 5-minute segments land during the call; transcribe + parse each as it finishes to
keep a running notes doc. True word-by-word live transcription isn't the goal here — a few minutes behind,
accurate and speaker-attributed, beats a live feed that's wrong.

## Caption fallback (when you truly can't record)
If recording isn't allowed or possible, and the platform gives you a transcript or caption text, paste it
or save it as a `.srt`/`.txt` and go straight to step 3/4. This is the "if applicable" path — the audio
route is preferred because it's not tied to the platform or its caption language.

## Honest limits
- **macOS needs BlackHole** (one-time) to record system audio; there's no app-level system capture without it.
- **Diarization** (`--diarize`) needs a Hugging Face token (pyannote) and is approximate — it separates
  speakers well in clean audio, less so with crosstalk; **relabel and sanity-check** against the transcript.
- **Taglish/Ilocano**: Whisper transcribes it; WhisperX word-alignment may degrade (English alignment is best).
- Notes are only as good as the audio — a good mic / clean call beats any model.
- Consent and recording laws vary; this skill records, it doesn't advise on legality.

## Checklist
- [ ] Consent from participants
- [ ] Audio captured (BlackHole aggregate, or Zoom native recording)
- [ ] Transcribed with the right lane (`--diarize` for speakers; language set)
- [ ] `notes_from_transcript.py` run → transcript.md + notes.md
- [ ] Notes written from the transcript (decisions/actions faithful, speakers relabeled)
- [ ] Delivered; recording kept or deleted per the participants' wishes

## Notes
Capture: `assets/record_meeting.sh`. Parser: `assets/notes_from_transcript.py`. Template:
`assets/meeting-notes.template.md`. Transcription reuses `av-production` (`captions.sh`).
