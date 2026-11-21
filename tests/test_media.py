import pytest

from oneframe import media
from tests.helpers import make_video, make_wav, probe

pytestmark = pytest.mark.skipif(not __import__("shutil").which("ffmpeg"), reason="sem ffmpeg")


def test_duration(tmp_path):
    make_wav(tmp_path / "a.wav", 2.0)
    assert media.duration(tmp_path / "a.wav") == pytest.approx(2.0, abs=0.1)


def test_fit_clip_exact_length_and_size_no_audio(tmp_path):
    make_video(tmp_path / "src.mp4", 2.0)
    media.fit_clip(tmp_path / "src.mp4", tmp_path / "out.mp4", 4.0, 640, 360, 24)  # repete o clipe
    info = probe(tmp_path / "out.mp4")
    assert info["duration"] == pytest.approx(4.0, abs=0.15)
    v = info["streams"]["video"]
    assert (v["width"], v["height"]) == (640, 360)
    assert "audio" not in info["streams"]


def test_slow_clip_caps_slowdown_at_1_6x(tmp_path):
    make_video(tmp_path / "ai.mp4", 2.0)
    media.slow_clip(tmp_path / "ai.mp4", tmp_path / "slow.mp4", 6.0, 640, 360, 24)
    assert probe(tmp_path / "slow.mp4")["duration"] == pytest.approx(6.0, abs=0.2)


def test_loudnorm_keeps_video_and_adds_aac(tmp_path):
    make_video(tmp_path / "v.mp4", 3.0)
    make_wav(tmp_path / "a.wav", 3.0)
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-i", str(tmp_path / "v.mp4"), "-i", str(tmp_path / "a.wav"),
                    "-c:v", "copy", "-c:a", "aac", str(tmp_path / "mix.mp4")], check=True, capture_output=True)
    media.loudnorm(tmp_path / "mix.mp4", tmp_path / "final.mp4")
    info = probe(tmp_path / "final.mp4")
    assert info["streams"]["video"]["codec_name"] == "h264"
    assert info["streams"]["audio"]["codec_name"] == "aac"
