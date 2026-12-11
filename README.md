# OneFrame

> **AI-first video pipeline for one-person businesses.** Você traz a opinião e a revisão; o OneFrame entrega o vídeo pronto.


Pipeline de vídeos para YouTube: **roteiro via OpenRouter**, **cenas de IA (Wan 2.2) numa GPU alugada**
e todo o resto **local** (voz Kokoro, legendas Whisper, visual Remotion, montagem FFmpeg, upload).

```
tema + suas notas
  → OpenRouter (script.json: narração + visual de cada cena)
  → Kokoro (voz por cena, local)
  → faster-whisper (legendas palavra a palavra + captions.srt)
  → visuais: texto animado (Remotion) | stock Pixabay | clipe IA (Wan 2.2 na GPU alugada)
  → Remotion render → FFmpeg loudnorm (-14 LUFS) → final.mp4 + metadata.json
  → você assiste e revisa → upload (privado por padrão)
```

## 1. Instalação local

Requisitos: **Python 3.10–3.12**, **Node 18+**, **FFmpeg** e **espeak-ng** (o Kokoro usa para português).

```bash
# Ubuntu/WSL: sudo apt install ffmpeg espeak-ng
# macOS:      brew install ffmpeg espeak-ng
# Windows:    winget install ffmpeg  +  instalador do espeak-ng (github.com/espeak-ng/espeak-ng/releases)

python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cd remotion && npm install && cd ..
cp .env.example .env    # preencha as chaves
```

Chaves no `.env`:
- `OPENROUTER_API_KEY`: https://openrouter.ai/keys. Em `OPENROUTER_MODEL`, use o nome exato que aparece em https://openrouter.ai/models.
- `PIXABAY_API_KEY`: gratuita em https://pixabay.com/api/docs/ (logado)
- `GPU_SERVER_URL` e `GPU_SERVER_TOKEN`: veja a seção 2.

Na primeira execução, o Kokoro (~330 MB) e o Whisper `small` (~500 MB) são baixados do Hugging Face.
O Remotion também baixa um Chrome headless (se a rede bloquear, aponte `REMOTION_BROWSER` para um Chrome instalado).

## 2. GPU alugada (RunPod, passo a passo)

1. Em runpod.io → **Pods** → **Deploy**: escolha **RTX 4090** (Community Cloud) e o template **RunPod PyTorch**.
2. Em *Edit Template*: **Volume Disk** de 60 GB (montado em `/workspace`, guarda o modelo entre sessões)
   e em **Expose HTTP Ports** coloque `8000`.
3. Abra o terminal web do pod e envie a pasta `gpu_server/` (por `git clone` do seu repo ou `scp`) para `/workspace/gpu_server`.
4. Rode:
   ```bash
   cd /workspace/gpu_server
   GPU_SERVER_TOKEN=um-token-longo-e-secreto bash start.sh
   ```
   O primeiro start baixa o modelo Wan 2.2 TI2V-5B (~20 GB) para `/workspace/hf`.
5. No seu `.env` local:
   ```
   GPU_SERVER_URL=https://<POD_ID>-8000.proxy.runpod.net
   GPU_SERVER_TOKEN=um-token-longo-e-secreto
   ```
6. Teste: `python -m oneframe gpu-test "slow cinematic drone shot over a misty pine forest at sunrise"`
   O terminal mostra quantos segundos o clipe levou: use isso para calcular o custo por cena.

**Pare o pod quando terminar** (a cobrança é por segundo enquanto ele está ligado; o volume parado continua cobrando um valor pequeno de armazenamento).
Se a GPU estiver desligada, o pipeline troca as cenas de IA por stock automaticamente.

No Vast.ai funciona igual: imagem PyTorch, porta 8000 exposta, e a URL fica `http://IP:PORTA_MAPEADA`.
Em GPUs de 48 GB+, use `WAN_CPU_OFFLOAD=0` para gerar mais rápido.

## 3. Uso

```bash
# Recomendado: gere só o roteiro, revise/edite, depois produza
python -m oneframe script "Why cloud GPUs got 10x cheaper" --minutes 6 --notes minhas_notas.md
# edite output/<job>/script.json
python -m oneframe make --job output/<job>

# Ou tudo de uma vez
python -m oneframe make "Why cloud GPUs got 10x cheaper" --minutes 6 --notes minhas_notas.md --music trilha.mp3

# Depois de assistir e revisar metadata.json:
python -m oneframe upload output/<job>                 # privado
python -m oneframe upload output/<job> --privacy public
```

Cada job é retomável: áudios, clipes e o roteiro já gerados são reaproveitados.
Para refazer uma cena, apague o `audio/scene_XX.wav` ou o `clips/scene_XX.mp4` dela e rode `make --job` de novo.
Para ajustar o visual, abra o editor ao vivo: `cd remotion && npx remotion studio src/index.ts --public-dir=../output/<job>`
e cole o conteúdo de `props.json` no painel de props.

## 4. Custos por vídeo (estimativa)

| Item | Custo |
|---|---|
| Roteiro (OpenRouter) | centavos, depende do modelo; o terminal mostra os tokens usados |
| Voz, legendas, render, stock | US$ 0 (local / Pixabay) |
| Clipes de IA | tempo de GPU × ~US$ 0,34/h (RTX 4090 Community). `MAX_AI_SCENES` limita a quantidade |

## 5. Para não ser desmonetizado (política de "conteúdo inautêntico")

O pipeline foi desenhado para você continuar sendo o autor:
- **`--notes` com a sua opinião, dados e experiência**: é o que torna o vídeo seu. Sem isso o roteiro sai genérico.
- **Revise o `script.json`** antes de produzir (fatos, números, tom).
- **Upload privado por padrão**: assista antes de publicar.
- Clipes de IA recebem o selo "AI-generated" e o upload marca `containsSyntheticMedia` quando houver clipes de IA.
- Créditos do Pixabay entram na descrição automaticamente.
- Use apenas música com licença (Biblioteca de áudio do YouTube, por exemplo).

## Estrutura

```
oneframe/       orquestrador Python (llm, tts, captions, stock, gpu_client, media, render, upload, pipeline)
gpu_server/     servidor FastAPI + Wan 2.2 para a GPU alugada (fila de jobs, token)
remotion/       composição React: cenas de texto, vídeo com zoom, legendas karaokê
skills/         skills do Claude: orquestradora, roteiro, produção e guardião de monetização
docs/           visão do produto, arquitetura, decisões e roadmap
output/<job>/   script.json, audio/, clips/, captions.srt, props.json, final.mp4, metadata.json (não versionado)

## Documentação

- [Guia de primeira execução](docs/primeira-execucao.md)
- [Visão e modelo OaaS](docs/visao.md)
- [Arquitetura](docs/arquitetura.md)
- [Decisões técnicas](docs/decisoes.md)
- [Roadmap](docs/roadmap.md)
- [Instruções para agentes](CLAUDE.md)
```
