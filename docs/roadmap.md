# Roadmap

## Agora (validar o pipeline)

Passo a passo em [primeira-execucao.md](primeira-execucao.md).

- [ ] Instalar dependências locais (Python, Node, FFmpeg, espeak-ng) e preencher o `.env`
- [ ] Subir o `gpu_server` num pod RTX 4090 e rodar `gpu-test` para medir o custo por clipe
- [ ] Gerar o primeiro vídeo com notas próprias, revisar e subir como privado
- [ ] Parar o pod depois do uso

## Próximo
- [ ] Legendas também nas cenas de texto (hoje só aparecem em cenas de vídeo)
- [ ] Variação de template por série (cor, ordem de cenas, formatos) para o portão 3 de monetização
- [ ] Gerar thumbnail
- [ ] Testes automatizados do pipeline (hoje o CI só compila e faz typecheck)

## Depois (OaaS)
- [ ] Definir a oferta: o que entra, prazo e preço por vídeo
- [ ] Fluxo de onboarding do cliente: coleta de notas e aprovação do roteiro
- [ ] Auditoria de canal como serviço
