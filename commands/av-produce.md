---
description: Run the seamless video flow end to end — cut, clean audio, caption, re-aspect, encode.
---
Load `av-production` and run the full back-half pipeline on the footage in $ARGUMENTS using
`assets/produce.sh`: optional silence-cut (auto-editor), audio denoise + loudness normalize (+ duck
music if a track is given), Whisper captions, re-aspect for the target platform (yt/reel/square),
and final H.264 encode. Ask only what's needed (target platform; music; burn-in vs soft captions).
Remind the user to proofread the generated SRT for names/jargon, and note the rights rule if any
source footage was downloaded. Deliver the finished video (+ the .srt if soft).
$ARGUMENTS
