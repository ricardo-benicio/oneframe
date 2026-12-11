"""Configuração dos testes: resolução pequena e dependências pesadas simuladas só quando faltam."""
import os
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Precisa vir antes de importar oneframe.config (CFG é lido uma vez, na importação).
os.environ.update(
    VIDEO_WIDTH="640",
    VIDEO_HEIGHT="360",
    VIDEO_FPS="24",
    VIDEO_LANGUAGE="en",
    MAX_AI_SCENES="1",
    OPENROUTER_API_KEY="",
    PIXABAY_API_KEY="",
    GPU_SERVER_URL="",
    GPU_SERVER_TOKEN="",
)

# `oneframe.tts` importa soundfile no topo; os testes nunca sintetizam voz de verdade.
try:
    import soundfile  # noqa: F401
except ImportError:
    sys.modules["soundfile"] = types.ModuleType("soundfile")
