import { Config } from "@remotion/cli/config";

// H.264, high quality, reel-friendly defaults. Studio + render both read this.
Config.setVideoImageFormat("jpeg");
Config.setCodec("h264");
Config.setCrf(18); // 18 = visually lossless-ish; raise for smaller files
Config.setOverwriteOutput(true);
