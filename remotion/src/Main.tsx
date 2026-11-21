import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import { Captions } from "./Captions";
import { TextScene } from "./TextScene";
import { VideoScene } from "./VideoScene";
import type { VideoProps } from "./types";

export const Main: React.FC<VideoProps> = ({ scenes, fps, accent, music, musicVolume, showCaptions }) => {
  let from = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0d12" }}>
      {scenes.map((scene, i) => {
        const frames = Math.max(1, Math.round(scene.duration * fps));
        const start = from;
        from += frames;
        return (
          <Sequence key={i} from={start} durationInFrames={frames} name={`Cena ${i + 1}`}>
            {scene.visual.type === "text" ? (
              <TextScene heading={scene.visual.heading} bullets={scene.visual.bullets ?? []} accent={accent} />
            ) : (
              <VideoScene src={scene.visual.src} label={scene.visual.label} />
            )}
            {scene.audio ? <Audio src={staticFile(scene.audio)} /> : null}
            {showCaptions && scene.visual.type === "video" ? (
              <Captions lines={scene.captions} accent={accent} />
            ) : null}
          </Sequence>
        );
      })}
      {music ? <Audio src={staticFile(music)} volume={musicVolume ?? 0.08} loop /> : null}
    </AbsoluteFill>
  );
};
