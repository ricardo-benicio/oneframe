# Guia de primeira execução

Objetivo: sair do zero e ter **um vídeo seu, revisado e enviado como privado ao YouTube**, validando cada serviço externo no caminho. Faça na ordem. Cada etapa tem um critério de "pronto" para você não avançar com algo quebrado.

> O pipeline foi testado com serviços simulados (CI: compilação, typecheck, 21 testes rápidos e 2 de render real). **OpenRouter, Kokoro, Whisper, Pixabay, Wan e upload ainda não foram exercitados de verdade.** É isso que este guia faz.

Tempo estimado: a primeira execução baixa cerca de 330 MB (Kokoro) e 500 MB (Whisper `small`), então reserve internet e disco.

---

## Etapa 0 — Contas e chaves (faça antes, leva uns 15 min)

| Para quê | Onde | Obrigatório? |
|---|---|---|
| Roteiro | Chave em https://openrouter.ai/keys (e crédito na conta) | sim |
| Stock | Chave gratuita em https://pixabay.com/api/docs/ (logado) | sim |
| Upload | Projeto no Google Cloud com a **YouTube Data API v3** ativada e credencial OAuth do tipo **Desktop app** (`client_secret.json`) | só na etapa 7 |
| Cenas de IA | Conta na RunPod (ou Vast.ai) com crédito | opcional, etapa 6 |

Para o OAuth: em *APIs e serviços → Tela de consentimento OAuth*, deixe o app em modo de teste e **adicione o seu e-mail como usuário de teste**. Sem isso o login do upload é recusado.

---

## Etapa 1 — Instalar

Requisitos: **Python 3.10–3.12**, **Node 18+**, **FFmpeg** e **espeak-ng** (o Kokoro usa para português).

```bash
# Ubuntu/WSL
sudo apt install ffmpeg espeak-ng
# macOS
brew install ffmpeg espeak-ng
# Windows: winget install ffmpeg  +  instalador do espeak-ng (github.com/espeak-ng/espeak-ng/releases)
```

```bash
git clone https://github.com/ricardo-benicio/oneframe && cd oneframe
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd remotion && npm ci && cd ..
```

**Pronto quando:** `ffmpeg -version`, `espeak-ng --version` e `node --version` respondem, e `pip install` terminou sem erro.

Se a rede bloquear o Chrome que o Remotion baixa, aponte `REMOTION_BROWSER` (etapa 2) para um Chrome/Chromium já instalado.

---

## Etapa 2 — Configurar o `.env`

```bash
cp .env.example .env
```

Preencha no mínimo:

```ini
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=...          # nome EXATO de https://openrouter.ai/models
PIXABAY_API_KEY=...
VIDEO_LANGUAGE=en             # en (CPM maior) ou pt
```

Deixe `GPU_SERVER_URL` e `GPU_SERVER_TOKEN` vazios por enquanto: sem GPU, as cenas de IA viram stock automaticamente. Nunca versione o `.env` (já está no `.gitignore`).

**Pronto quando:** o `OPENROUTER_MODEL` é um nome que aparece na página de modelos. O valor do `.env.example` (`anthropic/claude-sonnet-4.5`) pode não existir mais; conferir é a causa nº 1 de erro 400/404 na próxima etapa.

---

## Etapa 3 — Rodar os testes

```bash
pip install pytest
pytest -m "not slow"      # ~3 s, sem rede
pytest -m slow            # render real: precisa de Chrome (ou REMOTION_BROWSER) e leva ~1 min
```

**Pronto quando:** 21 testes rápidos e 2 de render passam. Se o `slow` falhar aqui, o problema é seu ambiente (Chrome, FFmpeg ou `npm ci`), não um serviço externo. Resolva agora.

---

## Etapa 4 — Escrever as suas notas e gerar só o roteiro

O que torna o vídeo seu são as notas: opinião, experiência e dados próprios. Sem elas o roteiro sai genérico, que é o padrão que o YouTube classifica como conteúdo inautêntico. Crie `notas.md`:

```markdown
# Tema: <o tema>
- Minha opinião: <o que eu defendo e por quê>
- Experiência própria: <o que eu vivi/testei, com números>
- Dados que eu verifiquei: <fato + fonte>
- O que a maioria erra: <ponto de vista contrário>
```

```bash
python -m oneframe script "Seu tema" --minutes 3 --notes notas.md
```

Há um modelo preenchido em [`examples/notas-carro-ia.md`](../examples/notas-carro-ia.md) (tema carro + IA): copie, troque os `[PREENCHER ...]` por experiência e dados seus e apague o bloco de instruções do topo.

Comece com **3 minutos**: é mais barato de refazer. Isso cria `output/<job>/script.json` e imprime os tokens usados.

**Pronto quando:** o comando termina com "N cenas" e o `script.json` existe. Erros comuns:

| Mensagem | Causa |
|---|---|
| `Defina OPENROUTER_API_KEY` ou HTTP 401 | chave ausente ou errada |
| HTTP 400/404 de modelo | `OPENROUTER_MODEL` inexistente |
| "O modelo não devolveu JSON" | rode de novo ou use um modelo mais forte |

---

## Etapa 5 — Revisar o roteiro (não pule)

Abra `output/<job>/script.json` e confira:

1. **Fatos:** toda afirmação com número, data ou nome. Corrija ou remova o que não confirmar.
2. **Gancho:** a cena 1 é `text` e promete algo concreto.
3. **Seu ponto de vista** aparece de forma explícita em pelo menos 2 cenas.
4. **Visuais:** a `query` de stock é filmável ("server room", não "cloud economics"), e há no máximo `MAX_AI_SCENES` cenas `ai`.
5. **Duração:** cerca de 150 palavras por minuto de narração.
6. **Título e descrição** entregam o que prometem, sem promessa de dinheiro fácil.

Se tiver as skills do Claude instaladas (`skills/`), peça o **portão 2** da `oneframe-monetizacao`. Ele dá uma nota de 0 a 12 e um parecer APROVADO, AJUSTAR ou BLOQUEAR.

---

## Etapa 6 — (Opcional) GPU alugada para as cenas de IA

Pule na primeira rodada se quiser validar o resto antes. Sem GPU o vídeo sai com stock no lugar das cenas de IA.

1. Em runpod.io → **Pods → Deploy**: **RTX 4090** (Community Cloud), template **RunPod PyTorch**.
2. Em *Edit Template*: **Volume Disk 60 GB** (montado em `/workspace`) e **Expose HTTP Ports** `8000`.
3. No terminal web do pod, envie a pasta `gpu_server/` para `/workspace/gpu_server` e rode:
   ```bash
   cd /workspace/gpu_server
   GPU_SERVER_TOKEN=um-token-longo-e-secreto bash start.sh
   ```
   O primeiro start baixa o Wan 2.2 TI2V-5B (cerca de 20 GB) para `/workspace/hf`.
4. No `.env` local:
   ```ini
   GPU_SERVER_URL=https://<POD_ID>-8000.proxy.runpod.net
   GPU_SERVER_TOKEN=um-token-longo-e-secreto
   ```
5. Teste e **anote os segundos**:
   ```bash
   python -m oneframe gpu-test "slow cinematic drone shot over a misty pine forest at sunrise"
   ```
   Custo por clipe = segundos × preço/hora ÷ 3600 (referência: cerca de US$ 0,34/h; confira o preço atual).

**Pronto quando:** o `gpu-test` salva `output/gpu-test.mp4` e você assiste ao clipe.

> **Pare o pod quando terminar.** A cobrança é por segundo enquanto ele está ligado, e o volume parado ainda cobra um pouco de armazenamento. Se a GPU estiver fora do ar, o pipeline troca as cenas de IA por stock sozinho.

---

## Etapa 7 — Produzir o vídeo

```bash
python -m oneframe make --job output/<job>
# opcional: --music trilha.mp3 (só música com licença)
```

Na primeira vez o Kokoro e o Whisper baixam seus modelos do Hugging Face; o Remotion pode baixar um Chrome. O terminal mostra cada etapa (`[voz]`, `[legendas]`, `[ia]`, `[stock]`, `[render]`).

Para refazer uma cena:
- narração nova: apague `audio/scene_XX.wav`;
- visual novo: apague `clips/scene_XX.mp4` (e o `raw/` dela, se quiser outro stock ou outro clipe de IA);
- rode `make --job` de novo. Só essa cena é refeita.

Para ajustar o visual ao vivo:
```bash
cd remotion && npx remotion studio src/index.ts --public-dir=../output/<job>
```
e cole o conteúdo de `props.json` no painel de props.

| Sintoma | Correção |
|---|---|
| Kokoro falha em pt / erro de espeak | instale o `espeak-ng` |
| Download do Kokoro ou Whisper falha | sem acesso ao Hugging Face; verifique rede e proxy |
| Pixabay 400/401 ou "nada para…" | chave errada, ou busca abstrata demais: troque a `query` no `script.json` |
| Remotion não baixa o Chrome | defina `REMOTION_BROWSER` |
| GPU 401 | token diferente no pod e no `.env` |
| GPU "out of memory" | mantenha `WAN_CPU_OFFLOAD=1` |

---

## Etapa 8 — Verificar antes de publicar

```bash
ffprobe -v error -show_entries stream=codec_name,width,height -show_entries format=duration output/<job>/final.mp4
ffmpeg -ss 5 -i output/<job>/final.mp4 -frames:v 1 frame_5s.png     # repita em 3 a 5 pontos
```

Confira:
- vídeo **h264 1920×1080** e áudio **aac**; duração igual à soma das cenas em `props.json`;
- **assista ao vídeo inteiro**: tela preta, legenda fora de sincronia, texto cortado, stock sem relação com a fala;
- `metadata.json`: título, descrição com os créditos do Pixabay e `contains_ai_video` correto (`true` só se houve clipe de IA de verdade).

---

## Etapa 9 — Publicar como privado

1. Coloque o `client_secret.json` na raiz do projeto.
2. Rode:
   ```bash
   python -m oneframe upload output/<job>
   ```
3. Na primeira vez o navegador abre para o OAuth (use o e-mail cadastrado como usuário de teste). O token fica em `.youtube_token.json`.
4. O vídeo sobe como **privado**, com `captions.srt` e a marca de conteúdo sintético quando há clipes de IA. Abra o link `https://youtu.be/<id>` e confira no YouTube Studio.

| Sintoma | Correção |
|---|---|
| 403 nas legendas | token antigo sem o escopo `force-ssl`: apague `.youtube_token.json` e autorize de novo |
| Quota excedida | a quota diária da API acabou; tente no dia seguinte |
| `containsSyntheticMedia` rejeitado | remova o campo em `oneframe/upload.py` e declare o conteúdo sintético no YouTube Studio |
| Vídeo fica privado e não deixa publicar | projetos de API não verificados podem ter uploads travados como privados; confira os requisitos de auditoria da YouTube Data API |

Só mude para `unlisted` ou `public` (`--privacy`) **depois** de assistir ao vídeo no YouTube e de passar pelo portão 3 de monetização.

---

## Checklist final

- [ ] `pytest` passa (21 rápidos + 2 de render)
- [ ] `OPENROUTER_MODEL` confirmado e roteiro gerado com as suas notas
- [ ] Roteiro revisado (fatos, gancho, ponto de vista)
- [ ] `final.mp4` verificado com `ffprobe` e assistido inteiro
- [ ] Créditos do Pixabay e `contains_ai_video` corretos no `metadata.json`
- [ ] Upload privado conferido no YouTube Studio
- [ ] **Pod da GPU parado** (se usou)
- [ ] Anotado: tokens do roteiro e segundos de GPU por clipe, para calcular o custo por vídeo

Depois de fechar o checklist, atualize as pendências em [decisoes.md](decisoes.md) (o que passou a estar testado) e marque os itens do [roadmap](roadmap.md).
