"""Legendas palavra a palavra com faster-whisper (local)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from .config import CFG


@lru_cache(maxsize=1)
def _model():
    from faster_whisper import WhisperModel

    compute = "int8" if CFG.whisper_device == "cpu" else "float16"
    return WhisperModel(CFG.whisper_model, device=CFG.whisper_device, compute_type=compute)


def words(audio_path: Path) -> list[dict]:
    """Devolve [{"text", "start", "end"}] em segundos relativos ao arquivo."""
    segments, _info = _model().transcribe(
        str(audio_path), language=CFG.language, word_timestamps=True, vad_filter=False
    )
    out = []
    for seg in segments:
        for w in seg.words or []:
            text = w.word.strip()
            if text:
                out.append({"text": text, "start": round(w.start, 3), "end": round(w.end, 3)})
    return out


def group_lines(word_list: list[dict], max_words: int = 6, max_gap: float = 0.6) -> list[dict]:
    """Agrupa palavras em linhas curtas de legenda."""
    lines: list[dict] = []
    current: list[dict] = []
    for w in word_list:
        if current and (len(current) >= max_words or w["start"] - current[-1]["end"] > max_gap):
            lines.append(_line(current))
            current = []
        current.append(w)
        if w["text"][-1:] in ".!?":
            lines.append(_line(current))
            current = []
    if current:
        lines.append(_line(current))
    return lines


def _line(ws: list[dict]) -> dict:
    return {"start": ws[0]["start"], "end": ws[-1]["end"], "words": ws}


def to_srt(lines: list[dict], path: Path) -> None:
    def ts(t: float) -> str:
        ms = int(round(t * 1000))
        h, ms = divmod(ms, 3_600_000)
        m, ms = divmod(ms, 60_000)
        s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"

    blocks = []
    for i, line in enumerate(lines, 1):
        text = " ".join(w["text"] for w in line["words"])
        blocks.append(f"{i}\n{ts(line['start'])} --> {ts(line['end'])}\n{text}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")
