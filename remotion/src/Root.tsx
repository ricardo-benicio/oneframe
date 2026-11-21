import { Composition } from "remotion";
import { Main } from "./Main";
import type { VideoProps } from "./types";

const preview: VideoProps = {
  fps: 30,
  width: 1920,
  height: 1080,
  accent: "#FFD23F",
  showCaptions: true,
  scenes: [
    {
      audio: "",
      duration: 3,
      visual: { type: "text", heading: "Abra o Studio com --public-dir", bullets: ["apontando para output/<job>"] },
      captions: [],
    },
  ],
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Main"
    component={Main}
    defaultProps={preview}
    fps={30}
    width={1920}
    height={1080}
    durationInFrames={90}
    calculateMetadata={({ props }) => {
      const total = props.scenes.reduce((s, sc) => s + Math.round(sc.duration * props.fps), 0);
      return {
        fps: props.fps,
        width: props.width,
        height: props.height,
        durationInFrames: Math.max(1, total),
      };
    }}
  />
);
