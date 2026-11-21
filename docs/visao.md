# Visão

**OneFrame** é um pipeline de vídeos para YouTube pensado para **uma pessoa só** (one-person business), com a IA fazendo o trabalho pesado (**AI-first**) e o criador entrando onde o valor está: opinião, notas e revisão.

## Princípios

1. **Autoria humana primeiro.** O vídeo nasce das notas do criador (`--notes`). Sem elas, o roteiro sai genérico e o risco de desmonetização sobe.
2. **Custo variável baixo.** Quase tudo roda local (voz, legendas, render, montagem). Só as cenas de IA usam GPU alugada (~US$ 0,34/h numa RTX 4090 Community).
3. **Revisão antes de publicar.** Upload sempre privado por padrão; publicar exige pedido explícito.
4. **Retomável e barato de refazer.** Cada etapa do job é reaproveitada; refazer uma cena é apagar um arquivo.

## Modelo OaaS (Outcome-as-a-Service)

A ideia de negócio: em vez de vender a ferramenta, vender o **resultado**, isto é, o vídeo pronto, revisado e publicado.

| Camada | Entrega | Quem faz |
|---|---|---|
| Pauta e roteiro | `script.json` com ponto de vista do cliente | OneFrame + cliente (notas) |
| Produção | `final.mp4`, legendas, metadados | OneFrame (pipeline) |
| Conformidade | Parecer APROVADO / AJUSTAR / BLOQUEAR | skill de monetização |
| Publicação | Upload privado e revisão; público só com aprovação | cliente |

Estratégia inicial (do histórico do projeto): canal em inglês (CPM maior), vídeos explicativos com Remotion, e oferta do pipeline como serviço.

> Premissa: "OaaS" foi lido como *Outcome-as-a-Service*. Ajuste este documento se o significado for outro.
