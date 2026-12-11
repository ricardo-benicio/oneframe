"""Render com Remotion (Node) usando a pasta do job como public dir."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .config import CFG


def render(job_dir: Path, props: dict, out_name: str = "render.mp4") -> Path:
    npx = shutil.which("npx")
    if not npx:
        raise RuntimeError("Node.js/npx não encontrado. Instale o Node 18+.")
    if not (CFG.remotion_dir / "node_modules").exists():
        raise RuntimeError("Rode `npm install` dentro da pasta remotion/ primeiro.")

    # O Remotion roda com cwd=remotion/: caminhos relativos ao projeto não existem lá.
    job_dir = Path(job_dir).resolve()
    props_path = job_dir / "props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")
    out = job_dir / out_name
    cmd = [
        npx, "remotion", "render", "src/index.ts", "Main", str(out),
        f"--props={props_path}",
        f"--public-dir={job_dir}",
        "--log=info",
    ]
    # Opcional: usar um Chrome já instalado em vez do que o Remotion baixa.
    browser = os.getenv("REMOTION_BROWSER", "").strip()
    if browser:
        cmd.append(f"--browser-executable={browser}")
    print("[render]", " ".join(cmd[1:4]), "...")
    proc = subprocess.run(cmd, cwd=CFG.remotion_dir)
    if proc.returncode != 0:
        raise RuntimeError("Remotion falhou (veja o log acima).")
    return out
