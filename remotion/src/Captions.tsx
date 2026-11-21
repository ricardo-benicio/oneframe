import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import type { CaptionLine } from "./types";

export const Captions: React.FC<{ lines: CaptionLine[]; accent: string }> = ({ lines, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const line = lines.find((l) => t >= l.start - 0.05 && t <= l.end + 0.25);
  if (!line) return null;

  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 110 }}>
      <div
        style={{
          fontFamily: "'Inter', Arial, sans-serif",
          fontSize: 64,
          fontWeight: 800,
          textAlign: "center",
          maxWidth: 1500,
          lineHeight: 1.2,
          textShadow: "0 4px 18px rgba(0,0,0,0.9)",
        }}
      >
        {line.words.map((w, i) => {
          const active = t >= w.start && t <= w.end + 0.05;
          return (
            <span key={i} style={{ color: active ? accent : "white", marginRight: 18 }}>
              {w.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
