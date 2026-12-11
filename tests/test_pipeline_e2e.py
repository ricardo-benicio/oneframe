"""Pipeline inteiro com serviços externos simulados (voz, Whisper, Pixabay) e GPU indisponível.

Roda de verdade: FFmpeg, Remotion (Chrome headless) e loudnorm. Valida a montagem, não a qualidade
da voz/legendas, que dependem de modelos do Hugging Face.
"""
import json
import os
import shutil
from pathlib import Path

import pytest

from oneframe import captions, pipeline, stock, tts
from oneframe.config import CFG
from tests.helpers import make_video, make_wav, probe

REMOTION_MODULES = CFG.remotion_dir / "node_modules"
BROWSER = os.getenv("REMOTION_BROWSER") or next(iter(sorted(Path("/opt/pw-browsers").glob("chromium-*/chrome-linux64/chrome"))), None)

pytestmark = [
    pytest.mark.slow,
    pytest.mark.skipif(not shutil.which("ffmpeg"), reason="sem ffmpeg"),
    pytest.mark.skipif(not shutil.which("npx") or not REMOTION_MODULES.exists(), reason="rode npm ci em remotion/"),
    pytest.mark.skipif(not BROWSER, reason="sem Chrome/Chromium (defina REMOTION_BROWSER)"),
]

SCRIPT = {
    "title": "Teste de ponta a ponta",
    "description": "Descrição do vídeo de teste.",
    "tags": ["teste"],
    "scenes": [
        {"narration": "Gancho do vídeo.", "visual": {"type": "text", "heading": "Gancho", "bullets": ["um", "dois"]}},
        {"narration": "Cena com stock.", "visual": {"type": "stock", "query": "server room"}},
        {"narration": "Cena de IA sem GPU.", "visual": {"type": "ai", "prompt": "slow cinematic drone shot over forest"}},
        {"narration": "Conclusão.", "visual": {"type": "text", "heading": "Fim"}},
    ],
}


def test_make_end_to_end(tmp_path, monkeypatch):
    monkeypatch.setenv("REMOTION_BROWSER", str(BROWSER))
    job = tmp_path / "job"
    job.mkdir()
    (job / "script.json").write_text(json.dumps(SCRIPT), encoding="utf-8")

    def fake_tts(text, out_path):
        make_wav(out_path, 2.0)
        return 2.0

    def fake_words(_audio):
        return [{"text": w, "start": i * 0.4, "end": i * 0.4 + 0.35} for i, w in enumerate("uma frase de teste.".split())]

    def fake_download(query, out_path, min_seconds=0, used=None):
        make_video(out_path, 5.0)
        return {"path": out_path, "credit": f"Autor Teste — https://pixabay.example/{query.replace(' ', '-')}"}

    monkeypatch.setattr(tts, "synthesize", fake_tts)
    monkeypatch.setattr(captions, "words", fake_words)
    monkeypatch.setattr(stock, "download", fake_download)

    final = pipeline.make("tema", job=job)

    # vídeo final
    info = probe(final)
    assert info["streams"]["video"]["codec_name"] == "h264"
    assert info["streams"]["audio"]["codec_name"] == "aac"
    assert (info["streams"]["video"]["width"], info["streams"]["video"]["height"]) == (CFG.width, CFG.height)
    assert info["duration"] == pytest.approx(4 * 2.0, abs=0.3)

    # artefatos do job
    props = json.loads((job / "props.json").read_text(encoding="utf-8"))
    assert [s["visual"]["type"] for s in props["scenes"]] == ["text", "video", "video", "text"]
    assert (job / "captions.srt").read_text(encoding="utf-8").startswith("1\n")
    assert not (job / "render.mp4").exists()  # intermediário removido

    # sem GPU: a cena de IA virou stock, então não há mídia sintética a declarar
    meta = json.loads((job / "metadata.json").read_text(encoding="utf-8"))
    assert meta["contains_ai_video"] is False
    assert meta["description"].count("Autor Teste") == 2  # créditos das 2 cenas de stock
    assert meta["language"] == "en"


def test_make_resumes_without_regenerating(tmp_path, monkeypatch):
    """Segunda execução reaproveita áudio e clipes: nenhuma síntese/download novo."""
    monkeypatch.setenv("REMOTION_BROWSER", str(BROWSER))
    job = tmp_path / "job"
    job.mkdir()
    (job / "script.json").write_text(json.dumps({**SCRIPT, "scenes": SCRIPT["scenes"][:2]}), encoding="utf-8")
    calls = {"tts": 0, "stock": 0}

    def fake_tts(text, out_path):
        calls["tts"] += 1
        make_wav(out_path, 1.5)
        return 1.5

    def fake_download(query, out_path, min_seconds=0, used=None):
        calls["stock"] += 1
        make_video(out_path, 3.0)
        return {"path": out_path, "credit": "c"}

    monkeypatch.setattr(tts, "synthesize", fake_tts)
    monkeypatch.setattr(captions, "words", lambda _a: [{"text": "oi.", "start": 0.0, "end": 0.3}])
    monkeypatch.setattr(stock, "download", fake_download)

    pipeline.make("tema", job=job)
    first = dict(calls)
    pipeline.make("tema", job=job)
    assert calls == first == {"tts": 2, "stock": 1}
