export type Word = { text: string; start: number; end: number };
export type CaptionLine = { start: number; end: number; words: Word[] };

export type Visual =
  | { type: "text"; heading: string; bullets?: string[] }
  | { type: "video"; src: string; label?: string };

export type Scene = {
  audio: string; // caminho relativo à pasta public (job)
  duration: number; // segundos
  visual: Visual;
  captions: CaptionLine[];
};

export type VideoProps = {
  fps: number;
  width: number;
  height: number;
  accent: string;
  music?: string | null;
  musicVolume?: number;
  showCaptions: boolean;
  scenes: Scene[];
};
