import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { twp } from "./signature";
import {
  Billboard,
  KineticText,
  TrackedOverlay,
  Captions,
  type Cue,
} from "./components";

export type MainVideoProps = {
  kicker: string;
  title: string;
  cta: string;
  accent: string;
  captions: Cue[];
  showTrackedOverlay: boolean;
};

// Scene lengths (frames @ 30fps). Total = 75 + 150 + 75 − 15 − 15 = 270.
const OPEN = 75;
const CONTENT = 150;
const CLOSE = 75;
const XD = 15; // transition length

export const MainVideo: React.FC<MainVideoProps> = ({
  kicker,
  title,
  cta,
  accent,
  captions,
  showTrackedOverlay,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: twp.canvas }}>
      <TransitionSeries>
        {/* OPENING BILLBOARD */}
        <TransitionSeries.Sequence durationInFrames={OPEN}>
          <Billboard kicker={kicker} title={title} accent={accent} variant="dark" />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: XD })}
        />

        {/* CONTENT SCENE — drop <OffthreadVideo src={staticFile('footage.mp4')}/> here */}
        <TransitionSeries.Sequence durationInFrames={CONTENT}>
          <AbsoluteFill
            style={{ backgroundColor: twp.canvas, justifyContent: "center", alignItems: "center" }}
          >
            <KineticText text={title} color={twp.ink1} size={84} />
            {showTrackedOverlay && <TrackedOverlay label="subject" accent={accent} />}
          </AbsoluteFill>
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-right" })}
          timing={linearTiming({ durationInFrames: XD })}
        />

        {/* CLOSING BILLBOARD (CTA / outro) */}
        <TransitionSeries.Sequence durationInFrames={CLOSE}>
          <Billboard title={cta} cta="ninoduque.vercel.app" accent={accent} variant="dark" />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      {/* CAPTION TRACK — overlays the whole piece */}
      <Sequence>
        <Captions cues={captions} />
      </Sequence>
    </AbsoluteFill>
  );
};
