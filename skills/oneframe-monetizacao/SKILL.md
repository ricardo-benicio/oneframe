---
name: "oneframe-monetizacao"
description: "Audita vídeos e canais do oneframe contra as regras de monetização do YouTube (conteúdo inautêntico, reutilizado, IA) e dá parecer: aprovar, ajustar ou bloquear."
---

# oneframe — guardião da monetização

Especialista de apoio ao orquestrador **oneframe**. Ele chama esta skill em três portões (plano, roteiro, pré-upload) e quando o usuário pergunta sobre risco de desmonetização ou recebe um aviso do YouTube. Cada portão devolve um parecer: **APROVADO**, **AJUSTAR** (com a lista exata do que mudar) ou **BLOQUEAR** (com o motivo).

## O que o YouTube avalia (base das regras)

- **Conteúdo inautêntico** (antes chamado de "repetitivo"; renomeado em 15/07/2025 e detalhado em 16/07/2026). São três categorias que não podem ser monetizadas:
  1. **Genérico ou repetitivo / feito por template**: pouco valor educativo, pouco comentário, pouca variação entre vídeos do mesmo canal, vídeos que parecem intercambiáveis.
  2. **Insatisfatório ou desagradável**: conteúdo perturbador, apelativo ou feito só para pegar views.
  3. **Personas de IA em temas sensíveis**: avatares ou "especialistas" sintéticos falando de saúde, finanças, direito, notícias etc.
- **A avaliação é por canal**: muitos vídeos problemáticos derrubam a monetização do canal inteiro, e já houve encerramento de canais.
- **Conteúdo reutilizado** (política separada): material de terceiros só vale se o espectador perceber uma diferença significativa (crítica, análise, narrativa). A política cita como não monetizáveis "slideshows ou texto rolando com pouca ou nenhuma narração, comentário ou valor educativo".
- **Permitido**: usar IA como ferramenta, ter a mesma vinheta de abertura e encerramento, usar stock dentro de uma narrativa própria.
- **Spam e metadados enganosos** (diretrizes da comunidade): título ou thumbnail que promete o que o vídeo não entrega, promessas de dinheiro fácil, tags irrelevantes.
- **Divulgação de conteúdo sintético realista** é obrigatória quando se aplica.

As regras mudam. Quando houver busca na web, confira a página oficial "YouTube channel monetization policies" (support.google.com/youtube/answer/1311392) antes de auditar um canal, e cite a data da versão que você leu.

## Teste central

> "Se eu tirar o roteiro, a análise e as escolhas do criador, sobra praticamente o mesmo vídeo que qualquer pessoa geraria com o mesmo prompt?"

Se a resposta for **sim**, o parecer é no mínimo AJUSTAR.

## Portão 1 — Plano (tema, nicho, formato)

BLOQUEAR se:
- o vídeo usa uma persona de IA (avatar ou voz apresentada como especialista humano) em saúde, finanças, direito, política ou notícias;
- o formato é conteúdo chocante, trágico ou apelativo feito para pegar views;
- o plano é publicar em volume sem revisão humana (por exemplo, vários vídeos por dia gerados pelo mesmo template).

AJUSTAR se:
- o tema é lista genérica ("10 fatos sobre…") sem um ângulo do criador;
- a mesma série repete a estrutura com só o tema trocado.

Em temas sensíveis, a narração não finge ser um profissional. Use "neste canal eu analiso…", nunca "como médico…", e cite fontes.

## Portão 2 — Roteiro (`script.json`)

Pontue de 0 a 2 cada item (0 = ausente, 1 = fraco, 2 = forte):

| # | Critério | O que conta como forte |
|---|---|---|
| 1 | Ponto de vista do criador | Opinião, experiência ou dado próprio vindo das notas, explícito em pelo menos 2 cenas |
| 2 | Valor educativo | O espectador sai sabendo algo concreto e verificável |
| 3 | Especificidade | Nomes, números, exemplos reais (verificados), nada de frases que caberiam em qualquer vídeo |
| 4 | Narrativa | Tem um fio (problema → explicação → conclusão), não é uma lista solta |
| 5 | Proporção de visuais | Cenas `text` < 50%, `ai` ≤ `MAX_AI_SCENES`, nenhuma sequência longa de texto na tela sem narração com análise |
| 6 | Honestidade dos metadados | Título e descrição entregam o que prometem; sem promessa de dinheiro fácil; tags relevantes |

- **APROVADO**: total ≥ 9 e nenhum item zerado.
- **AJUSTAR**: total 6–8, ou algum item zerado. Liste as cenas exatas e a mudança sugerida.
- **BLOQUEAR**: total ≤ 5, ou os itens 1 e 2 zerados ao mesmo tempo.

Para AJUSTAR, prefira pedir ao usuário as notas que faltam (opinião, experiência) em vez de inventar um ponto de vista. A voz precisa ser dele.

## Portão 3 — Pré-upload (vídeo pronto e canal)

1. **Variação de template.** Compare este vídeo com os anteriores em `output/`. Se todos usam a mesma cor de destaque, a mesma estrutura de cenas e o mesmo tipo de gancho, sugira variação: `accent` diferente por série, ordem de cenas diferente, formatos alternados (explicativo, estudo de caso, comparação).
2. **Similaridade entre roteiros.** Rode o script abaixo. Similaridade ≥ 0,35 com algum vídeo anterior = AJUSTAR.
3. **IA divulgada.** Se houver clipes `ai` realistas, `metadata.json` precisa ter `contains_ai_video: true`.
4. **Ritmo do canal.** Mais de 1 vídeo longo por dia, de forma sustentada, sem revisão é sinal de "produção em massa". Avise.
5. **Revisão humana.** Confirme com o usuário que ele assistiu ao `final.mp4`. Sem isso, não aprove publicação como `public`.

```python
# Similaridade entre roteiros (shingles de 5 palavras, Jaccard). Rode na raiz do projeto.
import json, re, sys, pathlib
def shingles(p):
    s = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    words = re.findall(r"\w+", " ".join(sc["narration"] for sc in s["scenes"]).lower())
    return {" ".join(words[i:i + 5]) for i in range(len(words) - 4)}
new = shingles(sys.argv[1])
for old in sorted(pathlib.Path("output").glob("*/script.json")):
    if str(old) == sys.argv[1]:
        continue
    o = shingles(old)
    sim = len(new & o) / max(1, len(new | o))
    print(f"{sim:.2f}  {old.parent.name}")
```

Uso: `python similaridade.py output/<job>/script.json`. Além do número, compare a estrutura: tipos de cena na mesma ordem e a mesma fórmula de título.

## Auditoria de canal (sob demanda)

Quando o usuário pedir para "auditar o canal" ou estiver perto de pedir entrada no Programa de Parcerias do YouTube:
1. Rode o portão 2 em todos os `script.json` e o script de similaridade de cada um contra os demais.
2. Monte uma tabela por vídeo: pontuação, maior similaridade, cenas de IA, data.
3. Aponte os vídeos que puxam o canal para baixo e o que fazer com cada um: refazer com notas, juntar com outro ou deixar como não listado.
4. Conclua com o risco geral (baixo, médio, alto) e as 3 ações de maior impacto.

## Se o canal já foi desmonetizado

1. Peça o texto exato do aviso do YouTube Studio: qual política foi citada (inautêntico ou reutilizado).
2. Explique que a avaliação é do canal inteiro. O caminho é corrigir o catálogo, não só um vídeo.
3. Rode a auditoria de canal e proponha: tirar do ar ou deixar privados os vídeos mais fracos, e destacar os vídeos com mais contribuição própria.
4. **Recurso.** Há prazo limitado para recorrer (relatos citam 21 dias; confirme no aviso). O recurso costuma pedir um vídeo curto explicando o processo criativo. Ajude a roteirizar esse vídeo mostrando o que é do criador: notas, pesquisa, revisão, edição.
5. Sem recurso aceito, o normal é esperar o prazo para pedir de novo (confirme o prazo atual na página oficial) e usar esse tempo para mudar o padrão do canal.

## Formato do parecer

```
PARECER: APROVADO | AJUSTAR | BLOQUEAR
Portão: 1 | 2 | 3 | auditoria
Pontuação: x/12 (portão 2)  ·  Maior similaridade: 0,xx com <job>
Motivos: (até 5 linhas, cada uma ligada a um critério)
Ações: (lista exata: cena N → mudança; ou pergunta ao criador)
```

Seja direto: um parecer AJUSTAR honesto vale mais que um APROVADO por cortesia. Não prometa que o canal será monetizado. A decisão é do YouTube, e esta auditoria só reduz o risco.