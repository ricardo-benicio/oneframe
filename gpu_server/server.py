"""Servidor Wan 2.2 (TI2V-5B) para rodar na GPU alugada (RunPod / Vast.ai).

Fila de jobs: o proxy da RunPod corta requisições longas (~100 s), e um clipe leva minutos,
então o cliente envia o prompt, recebe um id e consulta o status até o vídeo ficar pronto.

    GPU_SERVER_TOKEN=um-token-longo uvicorn server:app --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

import os
import queue
import threading
import time
import uuid
from pathlib import Path

import torch
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.utils import export_to_video
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

MODEL_ID = os.getenv("WAN_MODEL_ID", "Wan-AI/Wan2.2-TI2V-5B-Diffusers")
TOKEN = os.getenv("GPU_SERVER_TOKEN", "")
OUT_DIR = Path(os.getenv("WAN_OUT_DIR", "/workspace/wan_out"))
# Em 24 GB (RTX 4090/3090) o offload evita falta de memória em 720p; desligue em GPUs de 48 GB+.
CPU_OFFLOAD = os.getenv("WAN_CPU_OFFLOAD", "1") == "1"

DEFAULT_NEGATIVE = (
    "blurry, low quality, distorted, deformed, watermark, text, subtitles, logo, "
    "static frame, overexposed, jpeg artifacts, extra fingers, bad anatomy"
)

if not TOKEN:
    raise SystemExit("Defina GPU_SERVER_TOKEN antes de iniciar o servidor.")

OUT_DIR.mkdir(parents=True, exist_ok=True)
app = FastAPI(title="wan-server")
jobs: dict[str, dict] = {}
work: "queue.Queue[str]" = queue.Queue()
pipe = None


class JobIn(BaseModel):
    prompt: str = Field(min_length=3, max_length=2000)
    negative_prompt: str = DEFAULT_NEGATIVE
    width: int = 1280
    height: int = 704
    num_frames: int = 121  # ~5 s a 24 fps
    steps: int = 40
    guidance: float = 5.0
    seed: int | None = None


def auth(authorization: str = Header("")) -> None:
    if authorization != f"Bearer {TOKEN}":
        raise HTTPException(401, "token inválido")


def load_pipeline():
    vae = AutoencoderKLWan.from_pretrained(MODEL_ID, subfolder="vae", torch_dtype=torch.float32)
    p = WanPipeline.from_pretrained(MODEL_ID, vae=vae, torch_dtype=torch.bfloat16)
    if CPU_OFFLOAD:
        p.enable_model_cpu_offload()
    else:
        p.to("cuda")
    return p


def worker() -> None:
    global pipe
    pipe = load_pipeline()
    print(f"[wan] modelo carregado: {MODEL_ID}", flush=True)
    while True:
        job_id = work.get()
        job = jobs[job_id]
        job["status"] = "running"
        job["started"] = time.time()
        try:
            p: JobIn = job["params"]
            gen = torch.Generator("cuda").manual_seed(p.seed) if p.seed is not None else None
            frames = pipe(
                prompt=p.prompt,
                negative_prompt=p.negative_prompt,
                width=p.width,
                height=p.height,
                num_frames=p.num_frames,
                num_inference_steps=p.steps,
                guidance_scale=p.guidance,
                generator=gen,
            ).frames[0]
            path = OUT_DIR / f"{job_id}.mp4"
            export_to_video(frames, str(path), fps=24)
            job.update(status="done", path=str(path))
        except Exception as exc:  # noqa: BLE001 — o erro vai para o cliente
            job.update(status="error", error=repr(exc)[:1000])
            torch.cuda.empty_cache()
        finally:
            job["finished"] = time.time()


threading.Thread(target=worker, daemon=True).start()


@app.get("/health")
def health():
    return {"ready": pipe is not None, "queued": work.qsize(), "model": MODEL_ID}


@app.post("/jobs", dependencies=[Depends(auth)])
def create_job(body: JobIn):
    job_id = uuid.uuid4().hex[:12]
    jobs[job_id] = {"status": "queued", "params": body, "created": time.time()}
    work.put(job_id)
    return {"id": job_id, "position": work.qsize()}


@app.get("/jobs/{job_id}", dependencies=[Depends(auth)])
def job_status(job_id: str):
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(404, "job não encontrado")
    out = {k: v for k, v in job.items() if k not in ("params", "path")}
    if job.get("started") and job.get("finished"):
        out["seconds"] = round(job["finished"] - job["started"], 1)
    return out


@app.get("/jobs/{job_id}/video", dependencies=[Depends(auth)])
def job_video(job_id: str):
    job = jobs.get(job_id)
    if not job or job.get("status") != "done":
        raise HTTPException(404, "vídeo não está pronto")
    return FileResponse(job["path"], media_type="video/mp4")
