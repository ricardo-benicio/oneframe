"""Utilitários FFmpeg."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path


def _require(binary: str) -> str:
    path = shutil.which(binary)
    if not path:
        raise RuntimeError(f"{binary} não encontrado no PATH.")
    return path


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Falhou: {' '.join(cmd[:4])}...\n{proc.stderr[-1500:]}")


def duration(path: Path) -> float:
    out = subprocess.run(
        [_require("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(json.loads(out.stdout)["format"]["duration"])


def fit_clip(src: Path, dst: Path, seconds: float, width: int, height: int, fps: int) -> None:
    """Corta/repete o clipe para a duração exata, preenche o quadro e remove o áudio."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},fps={fps},setsar=1"
    )
    run([
        _require("ffmpeg"), "-y", "-stream_loop", "-1", "-i", str(src),
        "-t", f"{seconds:.3f}", "-vf", vf, "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        str(dst),
    ])


def slow_clip(src: Path, dst: Path, seconds: float, width: int, height: int, fps: int) -> None:
    """Para clipes de IA (~5 s): desacelera até 1,6x antes de repetir, para não parecer loop."""
    src_len = duration(src)
    factor = min(max(seconds / src_len, 1.0), 1.6)
    tmp = dst.with_suffix(".slow.mp4")
    run([
        _require("ffmpeg"), "-y", "-i", str(src),
        "-vf", f"setpts={factor:.3f}*PTS,minterpolate=fps={fps}", "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        str(tmp),
    ])
    fit_clip(tmp, dst, seconds, width, height, fps)
    tmp.unlink(missing_ok=True)


def loudnorm(src: Path, dst: Path) -> None:
    """Normaliza o volume para -14 LUFS (padrão do YouTube) e copia o vídeo."""
    run([
        _require("ffmpeg"), "-y", "-i", str(src),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        str(dst),
    ])
