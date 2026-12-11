"""Busca e download de vídeos de stock no Pixabay (gratuito, exige chave)."""
from __future__ import annotations

from pathlib import Path

import requests

from .config import CFG

SEARCH_URL = "https://pixabay.com/api/videos/"


def _best_file(video: dict, target_w: int) -> dict | None:
    # `videos` traz large/medium/small/tiny; `large` pode vir com url vazia.
    files = [f for f in (video.get("videos") or {}).values() if f.get("width") and f.get("url")]
    if not files:
        return None
    # Menor arquivo com largura >= alvo; se não houver, o maior disponível.
    big = sorted((f for f in files if f["width"] >= target_w), key=lambda f: f["width"])
    return big[0] if big else max(files, key=lambda f: f["width"])


def download(query: str, out_path: Path, min_seconds: float = 0, used: set[int] | None = None) -> dict | None:
    """Baixa o melhor vídeo para a busca. Devolve {"path", "credit"} ou None se nada servir."""
    if not CFG.pixabay_key:
        raise RuntimeError("Defina PIXABAY_API_KEY no .env")
    used = used if used is not None else set()
    resp = requests.get(
        SEARCH_URL,
        params={
            "key": CFG.pixabay_key,
            "q": query[:100],  # limite da API
            "per_page": 20,
            "video_type": "film",
            "safesearch": "true",
            "min_width": min(CFG.width, 1280),
        },
        timeout=30,
    )
    resp.raise_for_status()
    videos = resp.json().get("hits", [])
    # Prefere clipes que cobrem a cena sem precisar repetir.
    videos.sort(key=lambda v: (v.get("duration", 0) < min_seconds, -v.get("duration", 0)))
    for video in videos:
        if video["id"] in used:
            continue
        f = _best_file(video, CFG.width)
        if not f:
            continue
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(f["url"], stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(out_path, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
        used.add(video["id"])
        return {"path": out_path, "credit": f"{video.get('user') or 'Pixabay'} — {video.get('pageURL', '')}"}
    return None
