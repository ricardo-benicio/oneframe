# Arquitetura

```
tema + notas
  → llm.py          roteiro via OpenRouter (script.json: narração + visual de cada cena)
  → tts.py          Kokoro-82M, local (CPU), 1 WAV por cena
  → captions.py     faster-whisper, legendas palavra a palavra + captions.srt
  → stock.py        Pixabay (créditos entram na descrição)
  → gpu_client.py   cenas de IA no servidor Wan 2.2 (gpu_server/)
  → media.py        FFmpeg: ajuste de clipe, desaceleração de clipe de IA, loudnorm -14 LUFS
  → render.py       Remotion (props.json + pasta do job como public dir)
  → upload.py       YouTube Data API v3 (privado por padrão)
```

## Módulos

| Caminho | Responsabilidade |
|---|---|
| `oneframe/pipeline.py` | Orquestra as etapas; cada uma reaproveita o que já existe no job |
| `oneframe/config.py` | Configuração lida do `.env` (`CFG`) |
| `oneframe/__main__.py` | CLI: `make`, `script`, `gpu-test`, `upload` |
| `gpu_server/server.py` | FastAPI com fila de jobs e token; `/health`, `/jobs`, `/jobs/{id}`, `/jobs/{id}/video` |
| `remotion/src/` | `Main`, `TextScene`, `VideoScene` (zoom lento), `Captions` (karaokê), `types.ts` |
| `skills/` | Skills do Claude que operam o pipeline |

## Contrato do `script.json`

```json
{
  "title": "até 90 caracteres",
  "description": "2 a 4 parágrafos",
  "tags": ["até 15"],
  "scenes": [
    {"narration": "...", "visual": {"type": "text", "heading": "...", "bullets": ["..."]}},
    {"narration": "...", "visual": {"type": "stock", "query": "2-4 palavras em inglês"}},
    {"narration": "...", "visual": {"type": "ai", "prompt": "prompt em inglês, clipe de ~5 s"}}
  ]
}
```

O número de cenas `ai` é limitado por `MAX_AI_SCENES` (padrão 3) para controlar o custo de GPU.

## Fallbacks

- GPU indisponível → cenas `ai` viram `stock`.
- Stock sem resultado → a cena vira `text`.

## Estrutura de um job

`output/<job>/`: `script.json`, `audio/scene_XX.wav`, `raw/`, `clips/scene_XX.mp4`, `captions.srt`, `props.json`, `final.mp4`, `metadata.json`.
