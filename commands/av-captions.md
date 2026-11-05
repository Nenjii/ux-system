---
description: Generate captions/subtitles (SRT/VTT) for a video, and optionally burn them in.
---
Load `av-production` and caption the video in $ARGUMENTS. Pick the Whisper engine (whisper.cpp on
Mac, faster-whisper on NVIDIA, WhisperX for word-level/multi-speaker) and use `assets/captions.sh`
to produce an SRT. Proofread it for names, jargon, and acronyms. Deliver a soft SRT/VTT for
YouTube/seminars, or burn the captions in (readable, in the safe area) for social. If the user also
wants a transcript, output the plain text. Note the rights rule if any source footage was downloaded.
$ARGUMENTS
