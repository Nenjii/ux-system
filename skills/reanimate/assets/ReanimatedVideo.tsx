import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

/**
 * ReanimatedVideo — rebuild a reanimate motion spec as an EDITABLE Remotion composition.
 *
 * Drop `motion-spec.json` (from reanimate.py) into your Remotion project's public/ and import it,
 * optionally with the reference footage. Each recovered scene becomes a <Sequence>; the per-scene
 * motion hint (pan/tilt/zoom) is replayed as a Ken Burns transform you can then tune by hand in
 * Remotion Studio. Pairs with av-editor (drop this into that scaffold) and reanimate (the extractor).
 *
 * In Root.tsx:
 *   import spec from "../public/motion-spec.json";
 *   <Composition id="Reanimated" component={ReanimatedVideo}
 *     durationInFrames={Math.round(spec.duration * spec.fps)} fps={spec.fps}
 *     width={spec.size[0]} height={spec.size[1]}
 *     defaultProps={{ spec, footage: "reference.mp4" }} />
 */
export type Scene = {
  start_s: number;
  end_s: number;
  motion_hint: string;
  flow_dx?: number;
  flow_dy?: number;
  zoom_score?: number;
};
export type MotionSpec = {
  fps: number;
  duration: number;
  size: [number, number];
  scenes: Scene[];
  source?: string;
};

// Replay a recovered move as a CSS transform. p = 0..1 progress through the scene.
const kenBurns = (hint: string, p: number): string => {
  let scale = 1, x = 0, y = 0;
  if (hint.includes("zoom in")) scale = interpolate(p, [0, 1], [1, 1.15]);
  else if (hint.includes("zoom out")) scale = interpolate(p, [0, 1], [1.15, 1]);
  if (hint.includes("pans right")) x = interpolate(p, [0, 1], [0, -6]);
  else if (hint.includes("pans left")) x = interpolate(p, [0, 1], [0, 6]);
  if (hint.includes("tilts up")) y = interpolate(p, [0, 1], [0, 6]);
  else if (hint.includes("tilts down")) y = interpolate(p, [0, 1], [0, -6]);
  // a touch of scale on any pan so edges don't show
  if (x !== 0 || y !== 0) scale = Math.max(scale, 1.1);
  return `translate(${x}%, ${y}%) scale(${scale})`;
};

const SceneLayer: React.FC<{ sc: Scene; footage?: string; durationInFrames: number }> = ({
  sc,
  footage,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [0, durationInFrames], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#000" }}>
      <AbsoluteFill style={{ transform: kenBurns(sc.motion_hint, p), transformOrigin: "center center" }}>
        {footage ? (
          <OffthreadVideo src={staticFile(footage)} startFrom={Math.round(sc.start_s * fps)} />
        ) : (
          <AbsoluteFill
            style={{
              background: "#111",
              color: "#fff",
              alignItems: "center",
              justifyContent: "center",
              fontFamily: "sans-serif",
              fontSize: 48,
            }}
          >
            {sc.motion_hint}
          </AbsoluteFill>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const ReanimatedVideo: React.FC<{ spec: MotionSpec; footage?: string }> = ({ spec, footage }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {spec.scenes.map((sc, i) => {
        const from = Math.round(sc.start_s * fps);
        const durationInFrames = Math.max(1, Math.round((sc.end_s - sc.start_s) * fps));
        return (
          <Sequence key={i} from={from} durationInFrames={durationInFrames}>
            <SceneLayer sc={sc} footage={footage} durationInFrames={durationInFrames} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
