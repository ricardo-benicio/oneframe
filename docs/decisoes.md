# Decisões técnicas

Registro das escolhas feitas na sessão de 21/11/2026, com o motivo de cada uma.

| Decisão | Motivo |
|---|---|
| Roteiro via **OpenRouter** | Troca de modelo sem mudar o código; custo de centavos por vídeo |
| Voz com **Kokoro-82M** | Apache 2.0, roda em CPU, tem vozes pt-BR (`pf_dora`, `pm_alex`, `pm_santa`) |
| Legendas com **faster-whisper** | Local, timestamps por palavra |
| Visual com **Remotion** | Gratuito para indivíduos e empresas de até 3 pessoas; composição em React |
| Cenas de IA com **Wan 2.2 TI2V-5B** | 720p numa RTX 4090; licença aberta |
| **GPU alugada** (RunPod/Vast.ai) em vez de GPU local | ~US$ 0,34/h; só paga enquanto gera clipes |
| Upload **privado por padrão** | Revisão humana antes de publicar |
| Skill de **monetização** com 3 portões | A política de "conteúdo inautêntico" do YouTube avalia o canal inteiro |

## Política de monetização (resumo)

- Conteúdo genérico, repetitivo ou feito por template não é monetizável; vídeos intercambiáveis no mesmo canal pesam contra o canal inteiro.
- Persona de IA em saúde, finanças, direito ou notícias é bloqueada pela skill.
- Slideshows ou texto rolando com pouca narração não contam como conteúdo com valor agregado, então o template precisa variar entre séries.
- Conteúdo sintético realista precisa ser declarado (`containsSyntheticMedia`).

Confira sempre a página oficial de políticas do YouTube antes de decidir: as regras mudam.

## Limitações conhecidas

Ainda **não testados ponta a ponta**: OpenRouter, Kokoro, Whisper (download do Hugging Face), Pixabay, Wan real e upload no YouTube.
Pendências: conferir o nome exato do modelo no OpenRouter, medir o tempo por clipe no Wan com `gpu-test`, e validar os campos de legendas e `containsSyntheticMedia` no upload.
