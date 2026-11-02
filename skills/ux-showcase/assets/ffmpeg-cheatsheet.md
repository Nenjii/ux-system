# ffmpeg — the showcase cheat sheet

The one tool behind every export: turn screen captures and rendered frames into a clean
highlight video, a GIF, or a pitch clip. Install: `brew install ffmpeg` (macOS) / your package
manager. Keep the signature look: 1080p+, even dimensions, high quality, no watermark.

## Capture the live app
Screen-record the running platform (QuickTime, OBS, or `npx playwright` scripted clicks →
frames). Record at the target aspect (16:9 for a pitch/YouTube, 9:16 for social) and trim later.

## Trim
```bash
ffmpeg -i raw.mp4 -ss 00:00:03 -to 00:00:18 -c copy clip.mp4          # cut 3s–18s, no re-encode
```

## Concatenate clips (same codec/size)
```bash
printf "file 'intro.mp4'\nfile 'demo.mp4'\nfile 'outro.mp4'\n" > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy reel.mp4
```

## Add music / voiceover (and duck to clip length)
```bash
ffmpeg -i reel.mp4 -i track.mp3 -c:v copy -c:a aac -shortest reel_audio.mp4
```

## Overlay a frames render (Hyperframes/Remotion output) on a screen capture
```bash
ffmpeg -i screen.mp4 -i overlay.mov -filter_complex "[0][1]overlay=0:0:format=auto" out.mp4
```

## Export a crisp GIF (for a README/landing hero, ≤8–10s)
```bash
ffmpeg -i clip.mp4 -vf "fps=15,scale=720:-1:flags=lanczos,palettegen" pal.png
ffmpeg -i clip.mp4 -i pal.png -vf "fps=15,scale=720:-1:flags=lanczos,paletteuse" demo.gif
```

## Compress for upload without looking cheap
```bash
ffmpeg -i reel.mp4 -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a aac -b:a 160k web.mp4
```
`-crf 18–23` (lower = better), `yuv420p` for universal playback.

## Still frames for the pitch deck / thumbnail
```bash
ffmpeg -i reel.mp4 -ss 00:00:05 -frames:v 1 -q:v 2 cover.jpg
```

Rule of thumb: capture at the highest quality you can, edit/concat with `-c copy` to stay
lossless, and re-encode once at the end with CRF for the final upload.
