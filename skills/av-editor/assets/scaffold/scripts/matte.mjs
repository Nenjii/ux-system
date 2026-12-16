// Background removal (matting) with Remotion's first-party @remotion/video-matting.
// Separates a local video into a transparent foreground (the subject) that you then
// composite over any signature background in the timeline.
//
// Optional add-on — install only when you need it (GPU required):
//   npm i --save-exact @remotion/video-matting @huggingface/transformers mediabunny @mediabunny/server
//   node scripts/matte.mjs public/footage.mp4 public/foreground.webm
//
// IMPORTANT: @remotion/video-matting is new and evolving. This is the documented
// shape (registerMediabunnyServer → canUseVideoMatting → separateVideoLayers), but
// confirm the exact options/return for your installed version:
//   https://www.remotion.dev/docs/video-matting/node
//
// Hardware: needs a compatible GPU (ONNX Runtime WebGPU). No GPU → use a fallback:
//   • @imgly/background-removal (per-frame, slower, CPU-ok)
//   • rembg (Python, per-frame)
//   • a green-screen chroma key in ffmpeg/Remotion if the footage is shot on green.
//
// Output is WebM (VP9) with alpha. Drop it in the timeline:
//   <OffthreadVideo src={staticFile('foreground.webm')} />  over your background layer.

import { registerMediabunnyServer } from "@mediabunny/server";
import { canUseVideoMatting, separateVideoLayers } from "@remotion/video-matting";
import { writeFile } from "node:fs/promises";

const [input, output = "foreground.webm"] = process.argv.slice(2);
if (!input) {
  console.error("usage: node scripts/matte.mjs <input.mp4> [output.webm]");
  process.exit(1);
}

registerMediabunnyServer();

const model = "modnet"; // or "ben2-base"
if (!(await canUseVideoMatting({ model }))) {
  console.error(
    "Video matting not supported here (needs a compatible GPU).\n" +
      "Fallback: @imgly/background-removal, rembg, or a green-screen chroma key."
  );
  process.exit(2);
}

// Default (in-memory) output. For very large videos, stream with `outputWritable`
// and honor each chunk's `position` (writes are NOT append-only) — see the docs link above.
const result = await separateVideoLayers({ src: input, model });

// Normalize whatever the version returns (Blob | Uint8Array | ArrayBuffer) to a Buffer.
const bytes =
  typeof result?.arrayBuffer === "function"
    ? Buffer.from(await result.arrayBuffer())
    : Buffer.from(result?.data ?? result);
await writeFile(output, bytes);
console.log(`Wrote transparent foreground → ${output}`);
