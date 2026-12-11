---
name: "oneframe"
description: "Orquestra pedidos de vídeo para YouTube com o oneframe: setup, roteiro, portões de monetização, produção e upload, delegando às skills especializadas."
---

# oneframe — orquestrador

Ponto de entrada para qualquer pedido ligado ao pipeline oneframe (roteiro via OpenRouter, Wan 2.2 em GPU alugada, Kokoro + Whisper + Remotion + FFmpeg locais, upload pela YouTube Data API). Esta skill entende o pedido, confere o ambiente e repassa o trabalho para a skill certa:

- **oneframe-roteiro**: cria e revisa o `script.json`.
- **oneframe-monetizacao**: portões de risco de desmonetização, auditoria de canal e recurso.
- **oneframe-producao**: render, GPU, verificação, upload e erros.

## Passo 0 — Localizar o projeto

1. Procure uma pasta que contenha `oneframe/__main__.py`, `gpu_server/server.py` e `remotion/package.json` (no diretório atual, nas pastas conectadas ou em anexos). Se vier um `oneframe.zip`, extraia o arquivo numa pasta nova e vazia.
2. Se não encontrar, peça ao usuário o `oneframe.zip` ou o caminho da pasta. Não recrie o projeto do zero sem que ele peça.
3. Confira se `.env` existe. Se não existir, copie de `.env.example` e liste as chaves que faltam. Nunca imprima o valor de uma chave.

## Passo 1 — Classificar o pedido

| O usuário quer… | Faça |
|---|---|
| instalar, configurar, "não funciona" na instalação | Seção *Setup* abaixo |
| tema, roteiro, ideias, revisar ou editar um `script.json`, título e descrição | **oneframe-roteiro**, seguido do portão 2 da **oneframe-monetizacao** |
| risco de desmonetização, auditar canal, aviso do YouTube, recurso, entrada no Programa de Parcerias | **oneframe-monetizacao** |
| gerar ou renderizar o vídeo, refazer uma cena, testar ou ligar a GPU, erro no pipeline | **oneframe-producao** |
| subir para o YouTube | portão 3 da **oneframe-monetizacao** e depois **oneframe-producao** |
| "faça um vídeo sobre X" (ponta a ponta) | *Fluxo completo* abaixo |
| algo fora do pipeline | Responda normalmente, sem forçar o uso do projeto |

## Fluxo completo ("faça um vídeo sobre X")

1. **Coletar o mínimo.** Tema, idioma (`en` ou `pt`), duração (padrão: 5 min) e, principalmente, as **notas do criador**: opinião, experiência e dados próprios. Faça uma pergunta só, agrupando o que faltar. Se o usuário não estiver presente, siga com os padrões e diga no topo que suposições fez.
2. **Portão 1 — plano** → oneframe-monetizacao. Com BLOQUEAR, pare e explique; com AJUSTAR, aplique ou pergunte antes de seguir.
3. **Roteiro** → oneframe-roteiro. Gera `output/<job>/script.json`.
4. **Portão 2 — roteiro** → oneframe-monetizacao. Com AJUSTAR, volte à skill de roteiro com a lista de ações (no máximo 2 voltas; depois disso, leve a decisão ao usuário). Com BLOQUEAR, não produza.
5. **Ponto de revisão.** Mostre título, gancho, lista de cenas (tipo de visual de cada uma, quantas são de IA) e o parecer do portão 2, e pergunte se pode produzir. Pule essa pausa só se o usuário já tiver dito "pode produzir direto".
6. **Produção** → oneframe-producao. Gera `final.mp4`, `captions.srt` e `metadata.json`.
7. **Verificação.** Duração esperada, frames conferidos, áudio presente (ver produção).
8. **Portão 3 — pré-upload** → oneframe-monetizacao (variação de template, similaridade com vídeos anteriores, divulgação de IA, revisão humana).
9. **Entrega.** Envie o `final.mp4` (ou diga onde ele está) com uma linha de contexto: duração, nº de cenas, cenas de IA, tokens e segundos de GPU usados, e o parecer final de monetização.
10. **Upload só com confirmação explícita e portão 3 APROVADO**, por padrão como `private`. Nunca publique como `public` sem o usuário pedir com essas palavras.

## Setup

Confira nesta ordem e corrija o que faltar:
1. Python 3.10–3.12, `pip install -r requirements.txt` (de preferência num venv).
2. `ffmpeg` e `ffprobe` no PATH; `espeak-ng` instalado (o Kokoro precisa dele para pt-BR).
3. Node 18+ e `npm install` dentro de `remotion/`.
4. Chaves no `.env`: `OPENROUTER_API_KEY` e `OPENROUTER_MODEL` (o nome exato vem de openrouter.ai/models) e `PIXABAY_API_KEY`. `GPU_SERVER_URL` e `GPU_SERVER_TOKEN` são opcionais: sem GPU, as cenas de IA viram stock.
5. Upload: `client_secret.json` (OAuth do tipo "Desktop app", com a YouTube Data API v3 ativada no Google Cloud) na raiz do projeto.
6. Se o download do Chrome pelo Remotion for bloqueado, defina `REMOTION_BROWSER` com o caminho de um Chrome ou Chromium instalado.

## Regras que valem em todo o fluxo

- **Autoria humana.** O vídeo precisa refletir as notas e a revisão do usuário. Nunca proponha produção em massa sem revisão. O parecer da oneframe-monetizacao tem prioridade sobre pressa ou volume: não pule portões para entregar mais rápido.
- **Custos visíveis.** Respeite `MAX_AI_SCENES`. Ao terminar, informe os tokens (o pipeline imprime) e os segundos de GPU por clipe. Lembre de **parar o pod** quando a GPU não for mais usada.
- **Segredos.** Não mostre `.env`, `client_secret.json` nem `.youtube_token.json` e não os coloque em commits.
- **Fatos.** Não invente números, citações ou estudos. A skill de roteiro verifica afirmações factuais.
- **Música e imagens.** Use só material com licença (Pixabay, Biblioteca de áudio do YouTube ou arquivos do próprio usuário).