"""Legendas palavra a palavra com faster-whisper (local)."""
from __future__ import annotations

import difflib
import re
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


def _norm(s: str) -> str:
    return re.sub(r"[\W_]+", "", s.lower())


def _spread(tokens: list[str], t0: float, t1: float) -> list[dict]:
    """Distribui tokens sem correspondência entre t0 e t1, proporcional ao tamanho."""
    t1 = max(t0, t1)
    weights = [len(tok) + 1 for tok in tokens]
    total, acc, out = sum(weights), 0, []
    for tok, wt in zip(tokens, weights):
        out.append({"text": tok, "start": round(t0 + (t1 - t0) * acc / total, 3),
                    "end": round(t0 + (t1 - t0) * (acc + wt) / total, 3)})
        acc += wt
    return out


def align(text: str, asr: list[dict], duration: float | None = None) -> list[dict]:
    """Legenda com o texto EXATO do roteiro e os tempos do Whisper.

    O Whisper erra números, siglas e nomes ("R$ 81.950" vira "R $ 1 ,81 ,950"), mas acerta bem o
    momento de cada palavra. Alinhamos as palavras transcritas às do roteiro: as que casam herdam
    o tempo; as demais dividem o intervalo das palavras transcritas que ficaram no lugar delas.
    """
    script = text.split()
    if not script:
        return []
    asr = [w for w in asr if _norm(w["text"])]
    if not asr:
        return _spread(script, 0.0, duration) if duration else []
    a = [_norm(w["text"]) for w in asr]
    s = [_norm(tok) for tok in script]
    out: list[dict | None] = [None] * len(script)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, s, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                out[j1 + k] = {"text": script[j1 + k], "start": asr[i1 + k]["start"], "end": asr[i1 + k]["end"]}
        elif j2 > j1:
            if i2 > i1:
                t0, t1 = asr[i1]["start"], asr[i2 - 1]["end"]
            else:  # palavras do roteiro que o Whisper "engoliu": ocupam a folga entre vizinhas
                t0 = asr[i1 - 1]["end"] if i1 > 0 else 0.0
                t1 = asr[i1]["start"] if i1 < len(asr) else (duration or t0)
            out[j1:j2] = _spread(script[j1:j2], t0, t1)
    return out  # type: ignore[return-value]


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
