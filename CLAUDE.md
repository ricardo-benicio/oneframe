# OneFrame — instruções para agentes

Pipeline de vídeos para YouTube (Python + Remotion + GPU alugada). Leia `README.md` e `docs/arquitetura.md` antes de mexer.

## Comandos

```bash
python -m oneframe script "tema" --minutes 6 --notes notas.md   # só o roteiro
python -m oneframe make --job output/<job>                      # produz / retoma
python -m oneframe gpu-test "prompt em inglês"
python -m oneframe upload output/<job>                          # privado por padrão
python -m py_compile oneframe/*.py gpu_server/server.py         # checagem rápida
cd remotion && npm ci && npx tsc --noEmit                       # typecheck do TSX
```

## Regras

- Nunca versionar nem imprimir `.env`, `client_secret.json` ou `.youtube_token.json`.
- Upload sempre `private`, a menos que o usuário peça outra visibilidade com essas palavras.
- Não pule os portões da skill `oneframe-monetizacao`.
- Mudanças mínimas: após editar Python rode `py_compile`; após editar TSX rode `tsc --noEmit`.
- As skills em `skills/` são a fonte da verdade do fluxo de trabalho; mantenha-as em sincronia com o código (nomes de comando, campos do `metadata.json`).
