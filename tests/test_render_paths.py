"""O Remotion roda com cwd=remotion/, então render() precisa passar caminhos absolutos (sem rodar o Remotion)."""
import os
from pathlib import Path

from oneframe import render


def test_render_passes_absolute_paths_for_relative_job(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "job").mkdir()
    monkeypatch.setattr(render.shutil, "which", lambda _: "/usr/bin/npx")
    seen = {}

    def fake_run(cmd, cwd=None):
        seen["cmd"], seen["cwd"] = cmd, cwd
        return type("P", (), {"returncode": 0})()

    monkeypatch.setattr(render.subprocess, "run", fake_run)
    out = render.render(Path("job"), {"scenes": []})  # caminho RELATIVO, como em `make --job output/<job>`
    cmd = seen["cmd"]
    props = next(a for a in cmd if a.startswith("--props=")).split("=", 1)[1]
    public = next(a for a in cmd if a.startswith("--public-dir=")).split("=", 1)[1]
    assert os.path.isabs(props) and os.path.isabs(public) and os.path.isabs(cmd[5])
    assert out.is_absolute() and (tmp_path / "job" / "props.json").exists()
