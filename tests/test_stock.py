"""stock.download contra respostas no formato documentado em https://pixabay.com/api/docs/ (sem rede)."""
import dataclasses

import pytest

from oneframe import stock


def _video(vid, duration, user="Autor", large=""):
    def f(name, w, h, url=None):
        return {"url": url if url is not None else f"https://cdn.example/{vid}_{name}.mp4", "width": w, "height": h}

    return {
        "id": vid,
        "pageURL": f"https://pixabay.com/videos/id-{vid}/",
        "duration": duration,
        "user": user,
        "videos": {
            "large": f("large", 3840 if large else 0, 2160 if large else 0, large),
            "medium": f("medium", 1920, 1080),
            "small": f("small", 640, 360),
            "tiny": f("tiny", 480, 270),
        },
    }


class _Resp:
    def __init__(self, payload=None, chunks=(b"abc",)):
        self._payload, self._chunks = payload, chunks

    def raise_for_status(self):
        pass

    def json(self):
        return self._payload

    def iter_content(self, _):
        return iter(self._chunks)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


@pytest.fixture
def with_key(monkeypatch):
    monkeypatch.setattr(stock, "CFG", dataclasses.replace(stock.CFG, pixabay_key="k", width=1920))


def test_requires_key(tmp_path):
    with pytest.raises(RuntimeError, match="PIXABAY_API_KEY"):
        stock.download("forest", tmp_path / "a.mp4")


def test_picks_smallest_file_covering_width_ignoring_empty_large(with_key, tmp_path, monkeypatch):
    calls = []

    def fake_get(url, **kw):
        calls.append((url, kw))
        return _Resp({"hits": [_video(7, 12)]}) if url == stock.SEARCH_URL else _Resp()

    monkeypatch.setattr(stock.requests, "get", fake_get)
    out = tmp_path / "raw" / "s.mp4"
    got = stock.download("misty forest", out, 5)
    assert got == {"path": out, "credit": "Autor — https://pixabay.com/videos/id-7/"}
    assert out.read_bytes() == b"abc"
    assert calls[0][1]["params"]["key"] == "k" and calls[0][1]["params"]["q"] == "misty forest"
    assert calls[1][0] == "https://cdn.example/7_medium.mp4"  # 1920 >= alvo; large vazio é ignorado


def test_prefers_long_clips_skips_used_and_returns_none_when_empty(with_key, tmp_path, monkeypatch):
    hits = [_video(1, 4), _video(2, 20), _video(3, 9)]
    monkeypatch.setattr(
        stock.requests, "get", lambda url, **kw: _Resp({"hits": hits}) if url == stock.SEARCH_URL else _Resp()
    )
    used = {2}
    got = stock.download("x", tmp_path / "a.mp4", 8, used)
    assert "id-3" in got["credit"] and used == {2, 3}  # id 2 já usado; 3 cobre 8 s, 1 não

    monkeypatch.setattr(stock.requests, "get", lambda url, **kw: _Resp({"hits": []}))
    assert stock.download("nada", tmp_path / "b.mp4") is None
