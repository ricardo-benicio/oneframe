"""Busca e download de vídeos de stock na Pexels (gratuito, exige chave)."""
from __future__ import annotations

from pathlib import Path

import requests

from .config import CFG

SEARCH_URL = "https://api.pexels.com/videos/search"


def _best_file(video: dict, target_w: int) -> dict | None:
    files = [f for f in video.get("video_files", []) if f.get("width") and f.get("link")]
    if not files:
        return None
    # Menor arquivo com largura >= alvo; se não houver, o maior disponível.
    big = sorted((f for f in files if f["width"] >= target_w), key=lambda f: f["width"])
    return big[0] if big else max(files, key=lambda f: f["width"])


def download(query: str, out_path: Path, min_seconds: float = 0, used: set[int] | None = None) -> dict | None:
    """Baixa o melhor vídeo para a busca. Devolve {"path", "credit"} ou None se nada servir."""
    if not CFG.pexels_key:
        raise RuntimeError("Defina PEXELS_API_KEY no .env")
    used = used if used is not None else set()
    resp = requests.get(
        SEARCH_URL,
        headers={"Authorization": CFG.pexels_key},
        params={"query": query, "per_page": 15, "orientation": "landscape"},
        timeout=30,
    )
    resp.raise_for_status()
    videos = resp.json().get("videos", [])
    # Prefere clipes que cobrem a cena sem precisar repetir.
    videos.sort(key=lambda v: (v.get("duration", 0) < min_seconds, -v.get("duration", 0)))
    for video in videos:
        if video["id"] in used:
            continue
        f = _best_file(video, CFG.width)
        if not f:
            continue
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(f["link"], stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(out_path, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
        used.add(video["id"])
        user = video.get("user") or {}
        return {"path": out_path, "credit": f"{user.get('name', 'Pexels')} — {video.get('url', '')}"}
    return None
