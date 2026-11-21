"""Cliente do servidor Wan 2.2 que roda na GPU alugada."""
from __future__ import annotations

import time
from pathlib import Path

import requests

from .config import CFG


def _headers() -> dict:
    return {"Authorization": f"Bearer {CFG.gpu_token}"}


def available() -> bool:
    if not (CFG.gpu_url and CFG.gpu_token):
        return False
    try:
        r = requests.get(f"{CFG.gpu_url}/health", timeout=15)
        return r.ok and r.json().get("ready", False)
    except requests.RequestException:
        return False


def submit(prompt: str, seed: int | None = None) -> str:
    r = requests.post(
        f"{CFG.gpu_url}/jobs", headers=_headers(), json={"prompt": prompt, "seed": seed}, timeout=30
    )
    r.raise_for_status()
    return r.json()["id"]


def wait(job_id: str, out_path: Path, timeout: float = 1800, poll: float = 10) -> Path:
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.get(f"{CFG.gpu_url}/jobs/{job_id}", headers=_headers(), timeout=30)
        r.raise_for_status()
        status = r.json()
        if status["status"] == "done":
            out_path.parent.mkdir(parents=True, exist_ok=True)
            with requests.get(f"{CFG.gpu_url}/jobs/{job_id}/video", headers=_headers(), stream=True, timeout=300) as v:
                v.raise_for_status()
                with open(out_path, "wb") as fh:
                    for chunk in v.iter_content(1 << 20):
                        fh.write(chunk)
            print(f"[gpu] {job_id} pronto em {status.get('seconds')} s")
            return out_path
        if status["status"] == "error":
            raise RuntimeError(f"GPU falhou no job {job_id}: {status.get('error')}")
        time.sleep(poll)
    raise TimeoutError(f"Job {job_id} passou de {timeout} s")
