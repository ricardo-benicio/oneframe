---
name: "oneframe-producao"
description: "Produz, verifica e publica vídeos do oneframe: render, GPU alugada (Wan 2.2), refazer cenas, upload privado no YouTube e solução de erros."
---

# oneframe — produção, GPU e upload

Use quando o pedido for gerar ou renderizar o vídeo, refazer uma cena, operar a GPU alugada, subir para o YouTube ou investigar um erro do pipeline. Rode os comandos a partir da raiz do projeto, com o venv ativo.

## Comandos

| Objetivo | Comando |
|---|---|
| Produzir um job existente | `python -m oneframe make --job output/<job>` |
| Produzir do zero | `python -m oneframe make "tema" --minutes N --notes notas.md [--music trilha.mp3]` |
| Testar a GPU | `python -m oneframe gpu-test "prompt em inglês"` |
| Subir (privado) | `python -m oneframe upload output/<job>` |
| Subir com outra visibilidade | `--privacy unlisted` ou `--privacy public` (só com pedido explícito) |
| Editor visual ao vivo | `cd remotion && npx remotion studio src/index.ts --public-dir=../output/<job>` |

## Estrutura do job e retomada

`output/<job>/`: `script.json`, `audio/scene_XX.wav`, `raw/`, `clips/scene_XX.mp4`, `captions.srt`, `props.json`, `final.mp4`, `metadata.json`.

O `make --job` reaproveita tudo o que já existe. Para refazer uma cena:
- narração nova: apague `audio/scene_XX.wav`;
- visual novo: apague `clips/scene_XX.mp4` (e o `raw/` correspondente, se quiser outro stock ou outro clipe de IA);
- depois rode `make --job` de novo.

## GPU alugada (Wan 2.2)

1. Antes de produzir um vídeo com cenas `ai`, confira `GET {GPU_SERVER_URL}/health`. `ready: true` significa modelo carregado. Se o servidor estiver fora, o pipeline troca as cenas de IA por stock: avise o usuário antes de seguir, porque o resultado muda.
2. Primeiro uso num pod novo: rode `gpu-test` e anote os segundos por clipe. Custo estimado = segundos × preço/hora ÷ 3600 (RTX 4090 Community na RunPod: cerca de US$ 0,34/h; confira o preço atual).
3. Subir o servidor no pod: copie `gpu_server/` para `/workspace/gpu_server` e rode `GPU_SERVER_TOKEN=... bash start.sh`, com a porta HTTP 8000 exposta e volume em `/workspace`. URL na RunPod: `https://<POD_ID>-8000.proxy.runpod.net`.
4. Ao fim do trabalho, **lembre o usuário de parar o pod**. Você não tem acesso ao painel da RunPod, a menos que haja uma ferramenta para isso.

## Verificar antes de entregar (obrigatório)

1. `ffprobe` em `final.mp4`: deve ter vídeo h264 1920×1080 e áudio aac, e a duração deve bater com a soma das cenas em `props.json`.
2. Extraia de 3 a 5 frames (início, meio, cenas de IA, fim) com `ffmpeg -ss T -i final.mp4 -frames:v 1` e **olhe as imagens**. Procure tela preta, legenda fora de sincronia, texto cortado ou stock sem relação com a narração.
3. Confira `metadata.json`: título, descrição com créditos e `contains_ai_video` correto.
4. Relate em poucas linhas: duração, cenas por tipo, tokens do roteiro, segundos de GPU e problemas encontrados.

## Upload

- Só com confirmação explícita do usuário. O padrão é `private`.
- Na primeira vez, o OAuth abre o navegador. O token fica salvo em `.youtube_token.json`.
- O upload envia `captions.srt` e marca `containsSyntheticMedia` quando há clipes de IA.
- Devolva o link `https://youtu.be/<id>` e a visibilidade.

## Solução de erros

| Sintoma | Causa provável e correção |
|---|---|
| `Defina OPENROUTER_API_KEY` / OpenRouter 401 | chave ausente ou errada no `.env` |
| OpenRouter 400/404 de modelo | `OPENROUTER_MODEL` com nome inexistente; confira em openrouter.ai/models |
| "O modelo não devolveu JSON" | rode de novo ou use um modelo mais forte; em último caso, escreva o `script.json` pela skill de roteiro |
| Kokoro falha em pt / erro de espeak | instale `espeak-ng` |
| Download do Kokoro ou do Whisper falha | sem acesso ao Hugging Face; verifique rede/proxy |
| Pixabay 400/401 / "nada para…" | chave errada / busca abstrata demais: troque a `query` no `script.json` |
| Remotion não baixa o Chrome | defina `REMOTION_BROWSER` com um Chrome/Chromium instalado |
| `Rode npm install dentro de remotion/` | dependências do Node não instaladas |
| GPU 401 | `GPU_SERVER_TOKEN` diferente no pod e no `.env` |
| GPU erro com "out of memory" | mantenha `WAN_CPU_OFFLOAD=1`; ou diminua `num_frames`/resolução no `JobIn` do `server.py` |
| GPU timeout | o pod ainda está baixando o modelo (veja `/health`) ou caiu; confira o log do uvicorn |
| Upload 403 nas legendas | token antigo sem o escopo `force-ssl`: apague `.youtube_token.json` e autorize de novo |
| Upload: quota excedida | a quota diária da YouTube Data API acabou; tente no dia seguinte |
| Upload rejeita `containsSyntheticMedia` | remova esse campo em `oneframe/upload.py` e declare o conteúdo sintético no YouTube Studio |

Ao corrigir código do projeto, mude o mínimo necessário, rode `python -m py_compile oneframe/*.py` (e `npx tsc --noEmit` em `remotion/` se mexer em TSX) e diga ao usuário o que mudou.