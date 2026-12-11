---
name: "oneframe-roteiro"
description: "Cria, revisa e edita roteiros (script.json) do oneframe: gancho, cenas, visuais, checagem de fatos, título e descrição para YouTube."
---

# oneframe — roteiro

Produz o `output/<job>/script.json` que o pipeline consome. Use quando o pedido for sobre tema, roteiro, ideias de vídeo, revisão ou edição de cenas, título, descrição ou tags.

## Formato do script.json (obrigatório)

```json
{
  "title": "até 90 caracteres",
  "description": "2 a 4 parágrafos curtos",
  "tags": ["até 15"],
  "scenes": [
    {"narration": "1 a 4 frases faladas", "visual": {"type": "text", "heading": "curto", "bullets": ["no máx. 4"]}},
    {"narration": "...", "visual": {"type": "stock", "query": "2 a 4 palavras em inglês"}},
    {"narration": "...", "visual": {"type": "ai", "prompt": "prompt cinematográfico em inglês para um clipe de 5 s"}}
  ]
}
```

O texto de `narration`, `heading` e `bullets` vai no idioma do vídeo (`VIDEO_LANGUAGE` no `.env`). As `query` e `prompt` ficam sempre em inglês.

## Duas formas de gerar

1. **Pelo pipeline (OpenRouter):** `python -m oneframe script "tema" --minutes N --notes notas.md`. Ele cria a pasta do job e o `script.json`.
2. **Escrito por você:** crie a pasta `output/<AAAAMMDD-HHMM>-<slug>/` e escreva o `script.json` direto, seguindo o formato acima. Isso dispensa a chamada ao OpenRouter e é útil quando o usuário quer controle fino ou não tem chave.

Se o usuário passou notas em texto, salve em `notas.md` e use `--notes`, ou incorpore diretamente quando for escrever você mesmo.

## Checklist de qualidade (aplique sempre, inclusive em roteiros vindos do OpenRouter)

1. **Gancho.** A cena 1 é do tipo `text`, com uma frase de impacto que promete algo concreto.
2. **Ponto de vista.** As notas do criador aparecem de forma explícita (opinião, experiência, dados próprios). Se não houver notas, peça. Se o usuário não estiver presente, marque no topo da resposta que o roteiro ficou genérico.
3. **Fatos.** Toda afirmação com número, data, nome ou "estudos mostram" precisa ser verificada com busca na web quando ela estiver disponível. Corrija ou remova o que não se confirmar. Liste para o usuário as fontes usadas.
4. **Duração.** Cerca de 150 palavras por minuto de narração. Some as palavras e compare com a duração pedida.
5. **Visuais.**
   - `text` para números, listas e definições.
   - `stock` para ações e lugares comuns; a busca tem que ser filmável ("server room", não "cloud economics").
   - `ai` só quando nenhum stock mostraria a ideia, respeitando `MAX_AI_SCENES` (padrão 3). Cada cena de IA custa tempo de GPU.
   - Prompts de IA descrevem câmera, luz, sujeito e movimento, sem texto na imagem e sem pessoas reais ou marcas.
6. **Ritmo.** Nenhuma cena passa de cerca de 4 frases. Alterne os tipos de visual.
7. **Título e descrição.** Título específico e sem clickbait enganoso. A descrição resume o vídeo e pode incluir as fontes. Os créditos do Pixabay são adicionados automaticamente depois.

## Revisar ou editar um roteiro existente

- Leia o `script.json` do job e aplique o checklist. Mostre ao usuário só o que mudaria e por quê.
- Ao editar uma cena já produzida, avise que é preciso apagar `audio/scene_XX.wav` (se a narração mudou) e/ou `clips/scene_XX.mp4` (se o visual mudou). Assim o `make --job` refaz só essa cena.
- Mantenha o JSON válido. Depois de editar, confira com `python -c "import json;json.load(open('caminho'))"`.

## Entrega desta etapa

Resumo curto: título, gancho, nº de cenas por tipo, palavras e duração estimada, e afirmações verificadas ou removidas. Depois pergunte se pode seguir para a produção, a menos que o orquestrador já tenha autorização.