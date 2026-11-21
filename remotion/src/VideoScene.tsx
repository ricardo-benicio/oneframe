import { AbsoluteFill, interpolate, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export const VideoScene: React.FC<{ src: string; label?: string }> = ({ src, label }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  // Zoom lento (efeito Ken Burns) para dar movimento até a clipes parados.
  const scale = interpolate(frame, [0, durationInFrames], [1.0, 1.08]);
  const fade = interpolate(frame, [0, 8, durationInFrames - 8, durationInFrames], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: fade, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${scale})` }}>
        <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(transparent 55%, rgba(0,0,0,0.65))" }} />
      {label ? (
        <div
          style={{
            position: "absolute",
            top: 48,
            right: 56,
            color: "rgba(255,255,255,0.7)",
            fontSize: 26,
            fontFamily: "Arial, sans-serif",
          }}
        >
          {label}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
