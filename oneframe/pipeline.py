"""Orquestra: roteiro → narração → legendas → visuais → render → normalização."""
from __future__ import annotations

import json
import re
import shutil
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from . import captions, gpu_client, llm, media, stock, tts
from . import render as renderer
from .config import CFG


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50] or "video"


def new_job(topic: str) -> Path:
    job = CFG.output_dir / f"{datetime.now():%Y%m%d-%H%M}-{slugify(topic)}"
    job.mkdir(parents=True, exist_ok=True)
    return job


def step_script(job: Path, topic: str, minutes: float, notes: str) -> dict:
    path = job / "script.json"
    if path.exists():
        print("[script] usando script.json existente (edite à vontade e rode de novo)")
        return json.loads(path.read_text(encoding="utf-8"))
    script = llm.write_script(topic, minutes, notes)
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[script] {len(script['scenes'])} cenas — {script['title']}")
    return script


def step_voice(job: Path, script: dict) -> list[dict]:
    out = []
    for i, scene in enumerate(script["scenes"], 1):
        wav = job / "audio" / f"scene_{i:02}.wav"
        dur = media.duration(wav) if wav.exists() else tts.synthesize(scene["narration"], wav)
        out.append({"audio": f"audio/{wav.name}", "duration": round(dur, 3), "text": scene["narration"]})
        print(f"[voz] cena {i}: {dur:.1f} s")
    return out


def step_captions(job: Path, audio: list[dict]) -> list[list[dict]]:
    all_lines, srt_lines, offset = [], [], 0.0
    for a in audio:
        # Texto do roteiro + tempos do Whisper: o Whisper erra números e siglas.
        lines = captions.group_lines(captions.align(a["text"], captions.words(job / a["audio"]), a["duration"]))
        all_lines.append(lines)
        for line in lines:
            srt_lines.append({
                "start": line["start"] + offset,
                "end": line["end"] + offset,
                "words": line["words"],
            })
        offset += a["duration"]
    captions.to_srt(srt_lines, job / "captions.srt")
    print(f"[legendas] {len(srt_lines)} linhas → captions.srt")
    return all_lines


def step_visuals(job: Path, script: dict, audio: list[dict]) -> tuple[list[dict], list[str], bool]:
    """Devolve (visuais para o Remotion, créditos de stock, usou IA?)."""
    visuals: list[dict | None] = [None] * len(script["scenes"])
    credits: list[str] = []
    used_ids: set[int] = set()
    used_ai = False

    # 1) Envia todos os jobs de IA de uma vez (a GPU trabalha enquanto baixamos o stock).
    ai_jobs: dict[int, str] = {}
    gpu_ok = gpu_client.available()
    for i, scene in enumerate(script["scenes"]):
        v = scene["visual"]
        if v["type"] != "ai":
            continue
        clip = job / "clips" / f"scene_{i + 1:02}.mp4"
        if clip.exists():
            visuals[i] = {"type": "video", "src": f"clips/{clip.name}"}
            used_ai = True
        elif gpu_ok:
            ai_jobs[i] = gpu_client.submit(v["prompt"])
            print(f"[ia] cena {i + 1} enviada para a GPU")
        else:
            print(f"[ia] GPU indisponível — cena {i + 1} vai usar stock")
            scene["visual"] = {"type": "stock", "query": " ".join(v["prompt"].split()[:4])}

    # 2) Stock e cenas de texto.
    for i, scene in enumerate(script["scenes"]):
        if visuals[i] is not None or i in ai_jobs:
            continue
        v, dur = scene["visual"], audio[i]["duration"]
        if v["type"] == "text":
            visuals[i] = {"type": "text", "heading": v["heading"], "bullets": v.get("bullets", [])}
            continue
        clip = job / "clips" / f"scene_{i + 1:02}.mp4"
        credit_file = job / "raw" / f"scene_{i + 1:02}.credit.txt"
        if not clip.exists():
            raw = job / "raw" / f"scene_{i + 1:02}.mp4"
            got = stock.download(v["query"], raw, dur, used_ids)
            if not got:
                print(f"[stock] nada para '{v['query']}' — cena {i + 1} vira texto")
                visuals[i] = {"type": "text", "heading": scene["narration"][:70], "bullets": []}
                continue
            credits.append(got["credit"])
            credit_file.write_text(got["credit"], encoding="utf-8")  # sobrevive à retomada do job
            media.fit_clip(raw, clip, dur, CFG.width, CFG.height, CFG.fps)
        elif credit_file.exists():
            credits.append(credit_file.read_text(encoding="utf-8").strip())
        visuals[i] = {"type": "video", "src": f"clips/{clip.name}"}
        print(f"[stock] cena {i + 1}: {v['query']}")

    # 3) Recolhe os clipes de IA.
    def fetch(i: int) -> None:
        raw = job / "raw" / f"scene_{i + 1:02}_ai.mp4"
        gpu_client.wait(ai_jobs[i], raw)
        clip = job / "clips" / f"scene_{i + 1:02}.mp4"
        media.slow_clip(raw, clip, audio[i]["duration"], CFG.width, CFG.height, CFG.fps)
        visuals[i] = {"type": "video", "src": f"clips/{clip.name}", "label": "AI-generated"}

    if ai_jobs:
        used_ai = True
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(fetch, ai_jobs))

    missing = [i + 1 for i, v in enumerate(visuals) if v is None]
    if missing:
        raise RuntimeError(f"Cenas sem visual: {missing}")
    return visuals, credits, used_ai  # type: ignore[return-value]


def make(topic: str, minutes: float = 5.0, notes: str = "", job: Path | None = None,
         music: Path | None = None) -> Path:
    job = job or new_job(topic)
    print(f"[job] {job}")
    script = step_script(job, topic, minutes, notes)
    audio = step_voice(job, script)
    lines = step_captions(job, audio)
    visuals, credits, used_ai = step_visuals(job, script, audio)

    music_rel = None
    if music:
        shutil.copy(music, job / f"music{music.suffix}")
        music_rel = f"music{music.suffix}"

    props = {
        "fps": CFG.fps,
        "width": CFG.width,
        "height": CFG.height,
        "accent": "#FFD23F",
        "music": music_rel,
        "musicVolume": 0.08,
        "showCaptions": True,
        "scenes": [
            {"audio": a["audio"], "duration": a["duration"], "visual": v, "captions": l}
            for a, v, l in zip(audio, visuals, lines)
        ],
    }
    rendered = renderer.render(job, props)
    final = job / "final.mp4"
    media.loudnorm(rendered, final)
    rendered.unlink(missing_ok=True)

    meta = {
        "title": script["title"],
        "description": script["description"]
        + ("\n\nStock footage: Pixabay\n" + "\n".join(f"• {c}" for c in credits) if credits else ""),
        "tags": script["tags"][:15],
        "contains_ai_video": used_ai,
        "language": CFG.language,
    }
    (job / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n✅ Pronto: {final}\n   Assista, revise metadata.json e depois rode: python -m oneframe upload \"{job}\"")
    return final
