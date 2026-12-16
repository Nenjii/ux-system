import React from "react";
import { Composition } from "remotion";
import { z } from "zod";
import { zColor } from "@remotion/zod-types";
import { MainVideo } from "./MainVideo";

// This schema powers the editable props panel in Remotion Studio —
// change the title, CTA, accent, and captions live, no code needed.
const cue = z.object({
  text: z.string(),
  from: z.number(),
  durationInFrames: z.number(),
});

export const mainSchema = z.object({
  kicker: z.string(),
  title: z.string(),
  cta: z.string(),
  accent: zColor(),
  showTrackedOverlay: z.boolean(),
  captions: z.array(cue),
});

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="MainVideo"
      component={MainVideo}
      durationInFrames={270}
      fps={30}
      width={1920}
      height={1080}
      schema={mainSchema}
      defaultProps={{
        kicker: "The Walking Paradox",
        title: "Make it move.",
        cta: "Build yours.",
        accent: "#2563EB",
        showTrackedOverlay: false,
        captions: [
          { text: "Every layer stays editable.", from: 80, durationInFrames: 70 },
          { text: "Timeline, text, transitions — all here.", from: 155, durationInFrames: 60 },
        ],
      }}
    />
  );
};
