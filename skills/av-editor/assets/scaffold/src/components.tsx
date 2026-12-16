import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
  delayRender,
  continueRender,
  staticFile,
  Sequence,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Inter";
import { twp } from "./signature";

const { fontFamily } = loadFont();
const FONT = `${fontFamily}, ${twp.fontFamily}`;

/* --------------------------------------------------------------------------
 * KineticText — word-by-word staggered reveal (ease-out, snappy; ux-craft §6)
 * ------------------------------------------------------------------------ */
export const KineticText: React.FC<{
  text: string;
  color?: string;
  size?: number;
  weight?: number;
  delay?: number;
}> = ({ text, color = twp.ink1, size = 96, weight = 800, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(" ");
  return (
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        gap: "0.25em",
        justifyContent: "center",
        fontFamily: FONT,
        fontWeight: weight,
        fontSize: size,
        color,
        lineHeight: 1.05,
        letterSpacing: "-0.02em",
        maxWidth: "85%",
      }}
    >
      {words.map((w, i) => {
        const t = spring({
          frame: frame - delay - i * 3, // 3-frame stagger
          fps,
          config: twp.spring,
        });
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              opacity: t,
              transform: `translateY(${interpolate(t, [0, 1], [24, 0])}px)`,
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

/* --------------------------------------------------------------------------
 * Billboard — full-screen opening / closing bumper (title or CTA card)
 * ------------------------------------------------------------------------ */
export const Billboard: React.FC<{
  kicker?: string;
  title: string;
  cta?: string;
  accent?: string;
  variant?: "dark" | "light";
}> = ({ kicker, title, cta, accent = twp.accent, variant = "dark" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const bg = variant === "dark" ? twp.darkCanvas : twp.canvas;
  const ink = variant === "dark" ? twp.darkInk : twp.ink1;
  const rule = spring({ frame: frame - 6, fps, config: twp.spring });
  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        justifyContent: "center",
        alignItems: "center",
        gap: 28,
        fontFamily: FONT,
      }}
    >
      {kicker && (
        <div
          style={{
            opacity: spring({ frame, fps, config: twp.spring }),
            color: accent,
            fontWeight: 700,
            fontSize: 28,
            letterSpacing: "0.18em",
            textTransform: "uppercase",
          }}
        >
          {kicker}
        </div>
      )}
      <KineticText text={title} color={ink} delay={4} />
      {/* accent rule wipes in under the title */}
      <div
        style={{
          height: 4,
          width: interpolate(rule, [0, 1], [0, 320]),
          backgroundColor: accent,
          borderRadius: 2,
        }}
      />
      {cta && (
        <div
          style={{
            opacity: spring({ frame: frame - 18, fps, config: twp.spring }),
            color: ink,
            fontSize: 34,
            fontWeight: 500,
          }}
        >
          {cta}
        </div>
      )}
    </AbsoluteFill>
  );
};

/* --------------------------------------------------------------------------
 * TrackedOverlay — pins a label to a point tracked in footage (track.json)
 * Regenerate track.json with assets/motion-track.py; the overlay follows it.
 * ------------------------------------------------------------------------ */
type Track = {
  width: number;
  height: number;
  track: { frame: number; nx?: number; ny?: number; lost?: boolean }[];
};
export const TrackedOverlay: React.FC<{ label: string; accent?: string }> = ({
  label,
  accent = twp.accent,
}) => {
  const frame = useCurrentFrame();
  const [data, setData] = useState<Track | null>(null);
  const [handle] = useState(() => delayRender("load-track"));
  useEffect(() => {
    fetch(staticFile("track.json"))
      .then((r) => r.json())
      .then((d: Track) => {
        setData(d);
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle]);
  if (!data) return null;
  // nearest sample at or before the current frame
  const pts = data.track.filter((k) => !k.lost);
  if (pts.length === 0) return null;
  const cur = pts.reduce((a, b) => (b.frame <= frame ? b : a), pts[0]);
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          left: `${(cur.nx ?? 0) * 100}%`,
          top: `${(cur.ny ?? 0) * 100}%`,
          transform: "translate(-50%, -140%)",
          padding: "8px 14px",
          background: accent,
          color: "#fff",
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 28,
          borderRadius: 10,
          whiteSpace: "nowrap",
        }}
      >
        {label}
      </div>
    </AbsoluteFill>
  );
};

/* --------------------------------------------------------------------------
 * Captions — styled caption track; show the active cue by frame
 * ------------------------------------------------------------------------ */
export type Cue = { text: string; from: number; durationInFrames: number };
export const Captions: React.FC<{ cues: Cue[] }> = ({ cues }) => (
  <>
    {cues.map((c, i) => (
      <Sequence key={i} from={c.from} durationInFrames={c.durationInFrames}>
        <AbsoluteFill
          style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 90 }}
        >
          <div
            style={{
              fontFamily: FONT,
              fontWeight: 700,
              fontSize: 40,
              color: "#fff",
              background: "rgba(0,0,0,0.6)",
              padding: "8px 18px",
              borderRadius: 10,
              maxWidth: "80%",
              textAlign: "center",
            }}
          >
            {c.text}
          </div>
        </AbsoluteFill>
      </Sequence>
    ))}
  </>
);
