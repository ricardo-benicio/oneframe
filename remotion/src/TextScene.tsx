import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

const FONT = "'Inter', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif";

export const TextScene: React.FC<{ heading: string; bullets: string[]; accent: string }> = ({
  heading,
  bullets,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 200 } });
  const exit = interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  // Distribui os bullets na primeira metade da cena, acompanhando a fala.
  const step = bullets.length ? Math.min(fps * 1.2, (durationInFrames * 0.5) / bullets.length) : 0;

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(ellipse at 30% 20%, #1c2333 0%, #0b0d12 70%)",
        justifyContent: "center",
        padding: "0 160px",
        fontFamily: FONT,
        opacity: exit,
      }}
    >
      <div
        style={{
          width: interpolate(enter, [0, 1], [0, 140]),
          height: 10,
          background: accent,
          borderRadius: 5,
          marginBottom: 40,
        }}
      />
      <h1
        style={{
          color: "white",
          fontSize: heading.length > 40 ? 84 : 112,
          lineHeight: 1.05,
          fontWeight: 800,
          margin: 0,
          letterSpacing: -2,
          transform: `translateY(${interpolate(enter, [0, 1], [40, 0])}px)`,
          opacity: enter,
        }}
      >
        {heading}
      </h1>
      <div style={{ marginTop: 56 }}>
        {bullets.map((b, i) => {
          const s = spring({ frame: frame - 10 - i * step, fps, config: { damping: 200 } });
          return (
            <div
              key={i}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 28,
                color: "#d7dce6",
                fontSize: 52,
                margin: "18px 0",
                opacity: s,
                transform: `translateX(${interpolate(s, [0, 1], [-40, 0])}px)`,
              }}
            >
              <span style={{ width: 18, height: 18, borderRadius: 9, background: accent, flexShrink: 0 }} />
              {b}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
