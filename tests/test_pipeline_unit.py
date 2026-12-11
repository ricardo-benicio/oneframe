import dataclasses

from oneframe import pipeline


def test_slugify():
    assert pipeline.slugify("Por que GPUs na nuvem ficaram 10x mais baratas?") == "por-que-gpus-na-nuvem-ficaram-10x-mais-baratas"
    assert pipeline.slugify("???") == "video"
    assert len(pipeline.slugify("a" * 200)) <= 50


def test_new_job_creates_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "CFG", dataclasses.replace(pipeline.CFG, output_dir=tmp_path))
    job = pipeline.new_job("Meu tema")
    assert job.is_dir() and job.name.endswith("meu-tema")


def test_stock_credits_survive_job_resume(tmp_path, monkeypatch):
    """Retomar um job não pode perder os créditos da Pixabay (atribuição exigida na descrição)."""
    import pytest
    from oneframe import stock
    from tests.helpers import make_video

    if not __import__("shutil").which("ffmpeg"):
        pytest.skip("sem ffmpeg")

    def fake_download(query, out_path, min_seconds=0, used=None):
        make_video(out_path, 3.0)
        return {"path": out_path, "credit": "Autor — https://pixabay.example/x"}

    monkeypatch.setattr(stock, "download", fake_download)
    script = {"scenes": [{"narration": "x", "visual": {"type": "stock", "query": "server room"}}]}
    audio = [{"audio": "audio/scene_01.wav", "duration": 2.0}]

    _, first, _ = pipeline.step_visuals(tmp_path, {"scenes": [dict(script["scenes"][0])]}, audio)
    _, resumed, _ = pipeline.step_visuals(tmp_path, {"scenes": [dict(script["scenes"][0])]}, audio)
    assert first == resumed == ["Autor — https://pixabay.example/x"]
