"""Narração local com Kokoro-82M (roda em CPU)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

from .config import CFG

SAMPLE_RATE = 24000
PAUSE_SECONDS = 0.35  # respiro no fim de cada cena


@lru_cache(maxsize=1)
def _pipeline():
    from kokoro import KPipeline

    return KPipeline(lang_code=CFG.kokoro_lang_code, repo_id="hexgrad/Kokoro-82M", device=CFG.kokoro_device)


def synthesize(text: str, out_path: Path) -> float:
    """Gera um WAV e devolve a duração em segundos."""
    chunks = []
    for _graphemes, _phonemes, audio in _pipeline()(text, voice=CFG.voice, speed=CFG.kokoro_speed):
        if audio is None:
            continue
        chunks.append(np.asarray(audio, dtype=np.float32))
    if not chunks:
        raise RuntimeError(f"Kokoro não gerou áudio para: {text[:60]}")
    chunks.append(np.zeros(int(SAMPLE_RATE * PAUSE_SECONDS), dtype=np.float32))
    audio = np.concatenate(chunks)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out_path, audio, SAMPLE_RATE)
    return len(audio) / SAMPLE_RATE
