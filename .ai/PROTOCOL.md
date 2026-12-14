# Protocolo de Colaboração — OpenCode x ChatGPT (SIGAT)

## Objetivo
Manter um canal assíncrono de colaboração no GitHub para que o ChatGPT acompanhe o trabalho técnico executado pelo OpenCode no projeto SIGAT sem transferência manual de logs pelo usuário.

## Papéis
- **OpenCode**: execução técnica (diagnóstico, implementação, testes, commits, publicação de relatórios).
- **ChatGPT**: arquitetura, análise, revisão e direcionamento técnico.
- **Usuário**: valida decisões de produto/negócio e autoriza mudanças sensíveis.

## Branch de trabalho para comunicação
- Branch dedicada: `ai/chatgpt-collaboration`
- A branch `main` não deve receber alterações nesta etapa inicial.
- Documentação/relatórios de colaboração devem ser publicados nesta branch.

## Arquivos de comunicação
- `.ai/STATUS.md`: estado atual do projeto, resumo executivo e diagnóstico.
- `.ai/CHATGPT_INBOX.md`: perguntas, decisões pendentes e itens que exigem revisão do ChatGPT.
- `.ai/OPENCODE_LOG.md`: histórico cronológico resumido das atividades executadas.
- `.ai/PROTOCOL.md`: este protocolo.

## Rotina obrigatória após cada etapa relevante
1. Atualizar `.ai/STATUS.md`.
2. Registrar a atividade em `.ai/OPENCODE_LOG.md`.
3. Registrar dúvidas/decisões pendentes em `.ai/CHATGPT_INBOX.md` (quando houver).
4. Informar arquivos alterados.
5. Informar testes executados e resultados.
6. Registrar o commit correspondente (quando existir).
7. Fazer push das atualizações para a branch `ai/chatgpt-collaboration`.

## Regras de registro
- Registrar apenas fatos objetivos: ações, evidências, decisões técnicas, riscos e resultados.
- Não registrar pensamentos internos privados.
- Sempre incluir caminhos de arquivos e comandos/testes relevantes.
- Quando algo não puder ser testado, registrar o motivo.

## Segurança e privacidade
- **Nunca** publicar senhas, tokens, chaves de API, credenciais ou dados sensíveis.
- **Nunca** commitar arquivos `.env` ou dumps com segredos.
- O repositório é público: manter relatórios livres de informações confidenciais.
- Não sobrescrever alterações existentes sem análise.
- Preservar funcionalidades atuais; evitar mudanças funcionais grandes sem autorização.

## Escopo desta primeira etapa
- Criar estrutura `.ai/`.
- Publicar documentação na branch dedicada.
- Realizar diagnóstico técnico (sem refatorações funcionais grandes).
- Reportar achados e próximas etapas para revisão do ChatGPT.
