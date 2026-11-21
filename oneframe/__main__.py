"""CLI.

    python -m oneframe make "tema do vídeo" --minutes 6 --notes notas.md
    python -m oneframe make --job output/20261121-1630-tema        # retoma / re-renderiza
    python -m oneframe script "tema"                                # só o roteiro, para revisar
    python -m oneframe gpu-test "a slow drone shot over a misty forest"
    python -m oneframe upload output/20261121-1630-tema --privacy private
"""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(prog="oneframe")
    sub = ap.add_subparsers(dest="cmd", required=True)

    mk = sub.add_parser("make", help="gera o vídeo completo")
    mk.add_argument("topic", nargs="?", default="")
    mk.add_argument("--minutes", type=float, default=5.0)
    mk.add_argument("--notes", type=Path, help="arquivo com sua opinião/pontos (recomendado)")
    mk.add_argument("--job", type=Path, help="pasta de um job existente para retomar")
    mk.add_argument("--music", type=Path, help="trilha de fundo (mp3/wav com licença)")

    sc = sub.add_parser("script", help="só gera o roteiro (script.json) para você editar")
    sc.add_argument("topic")
    sc.add_argument("--minutes", type=float, default=5.0)
    sc.add_argument("--notes", type=Path)

    gt = sub.add_parser("gpu-test", help="testa o servidor Wan na GPU alugada")
    gt.add_argument("prompt")

    up = sub.add_parser("upload", help="sobe o final.mp4 do job para o YouTube")
    up.add_argument("job", type=Path)
    up.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")

    args = ap.parse_args()

    if args.cmd in ("make", "script"):
        from . import pipeline

        notes = args.notes.read_text(encoding="utf-8") if args.notes else ""
        if args.cmd == "script":
            job = pipeline.new_job(args.topic)
            pipeline.step_script(job, args.topic, args.minutes, notes)
            print(f"Edite {job / 'script.json'} e rode: python -m oneframe make --job \"{job}\"")
            return
        if not args.topic and not args.job:
            ap.error("informe um tema ou --job")
        pipeline.make(args.topic, args.minutes, notes, job=args.job, music=args.music)

    elif args.cmd == "gpu-test":
        from . import gpu_client

        if not gpu_client.available():
            raise SystemExit("Servidor da GPU indisponível (confira GPU_SERVER_URL/TOKEN e /health).")
        out = Path("output/gpu-test.mp4")
        gpu_client.wait(gpu_client.submit(args.prompt), out)
        print(f"Salvo em {out}")

    elif args.cmd == "upload":
        from . import upload

        upload.upload(args.job, args.privacy)


if __name__ == "__main__":
    main()
