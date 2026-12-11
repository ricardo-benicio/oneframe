"""Configuração carregada do .env."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _get(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


@dataclass(frozen=True)
class Config:
    # OpenRouter
    openrouter_key: str = _get("OPENROUTER_API_KEY")
    openrouter_model: str = _get("OPENROUTER_MODEL", "anthropic/claude-sonnet-4.5")

    # Idioma / voz
    language: str = _get("VIDEO_LANGUAGE", "en")  # en | pt
    kokoro_voice: str = _get("KOKORO_VOICE", "")  # vazio = padrão do idioma
    kokoro_speed: float = float(_get("KOKORO_SPEED", "1.0"))
    kokoro_device: str = _get("KOKORO_DEVICE", "cpu")  # cpu | cuda (GPUs antigas quebram no cuDNN)

    # Legendas
    whisper_model: str = _get("WHISPER_MODEL", "small")
    whisper_device: str = _get("WHISPER_DEVICE", "cpu")

    # Stock
    pixabay_key: str = _get("PIXABAY_API_KEY")

    # GPU alugada (servidor gpu_server/server.py)
    gpu_url: str = _get("GPU_SERVER_URL").rstrip("/")
    gpu_token: str = _get("GPU_SERVER_TOKEN")
    max_ai_scenes: int = int(_get("MAX_AI_SCENES", "3"))

    # Saída
    width: int = int(_get("VIDEO_WIDTH", "1920"))
    height: int = int(_get("VIDEO_HEIGHT", "1080"))
    fps: int = int(_get("VIDEO_FPS", "30"))
    output_dir: Path = ROOT / _get("OUTPUT_DIR", "output")
    remotion_dir: Path = ROOT / "remotion"

    @property
    def voice(self) -> str:
        if self.kokoro_voice:
            return self.kokoro_voice
        return "pm_alex" if self.language == "pt" else "am_michael"

    @property
    def kokoro_lang_code(self) -> str:
        # Kokoro: 'a' = inglês americano, 'p' = português brasileiro
        return "p" if self.language == "pt" else "a"


CFG = Config()
