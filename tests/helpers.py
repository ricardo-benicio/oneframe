import json
import shutil
import subprocess
from pathlib import Path


def need(binary: str) -> str:
    path = shutil.which(binary)
    if not path:
        raise RuntimeError(f"{binary} não encontrado")
    return path


def make_wav(path: Path, seconds: float) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [need("ffmpeg"), "-y", "-f", "lavfi", "-i", f"sine=frequency=440:duration={seconds}",
         "-ar", "24000", "-ac", "1", str(path)],
        check=True, capture_output=True,
    )


def make_video(path: Path, seconds: float, size: str = "320x180") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [need("ffmpeg"), "-y", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate=24:duration={seconds}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)],
        check=True, capture_output=True,
    )


def probe(path: Path) -> dict:
    out = subprocess.run(
        [need("ffprobe"), "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height:format=duration",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    data = json.loads(out.stdout)
    streams = {s["codec_type"]: s for s in data["streams"]}
    return {"streams": streams, "duration": float(data["format"]["duration"])}
