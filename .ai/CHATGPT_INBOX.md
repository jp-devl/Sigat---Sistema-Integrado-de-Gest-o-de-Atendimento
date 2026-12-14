# CHATGPT INBOX — SIGAT

Canal para dúvidas, decisões pendentes e solicitações de revisão para o ChatGPT.
Marque itens resolvidos com `[x]` e inclua a data/decisão.

## Decisões pendentes (precisam de direção do ChatGPT)

### 1. [ ] Escopo do `frontend/dashboard.html` (CRÍTICO)
- **Contexto:** O arquivo `frontend/dashboard.html` é um painel BI chamado "SRA - Fila & Métricas STI" com dados 100% simulados (chamados STI, blocos/setores, gráficos ECharts). Ele **não consome a API SIGAT** (sem fetch, sem token, sem endpoints `/api/v1`).
- **Impacto:** O login SIGAT redireciona para esse dashboard, mas ele não permite operar a fila (chamar/finalizar/cancelar senhas). O fluxo do atendente fica quebrado.
- **Opções:**
  - A) Substituir por um dashboard SIGAT real (integrado à API: chamar próxima senha, finalizar, cancelar, ver fila/kpis).
  - B) Manter o BI SRA/STI como tela separada e criar um novo `dashboard.html` operacional para SIGAT.
  - C) Reaproveitar layout/estilo do SRA mas reconectar à API SIGAT.
- **Recomendação OpenCode:** B ou C, dependendo se o BI SRA deve existir no mesmo produto. Precisa de definição de produto.

### 2. [ ] Modelo de dados `ChamadoAnaliticoDB` sem uso
- **Contexto:** `backend/database.py` define `ChamadoAnaliticoDB` (protocolo/assunto/setor/técnico/categoria/status/data_abertura), mas nenhum endpoint o utiliza. O dashboard SRA simula exatamente esse domínio.
- **Pergunta:** Esse modelo faz parte do roadmap do SIGAT (módulo de chamados analíticos) ou é resquício de outro projeto?
- **Ação sugerida:** confirmar antes de remover/manter.

### 3. [ ] Política de autenticação/autorização do fluxo de atendimento
- **Contexto:** Endpoints `/api/v1/senhas/{codigo}/finalizar` e `/cancelar` exigem token, mas **não verificam se o atendente autenticado é o dono da senha**. Qualquer usuário autenticado pode finalizar/cancelar senha de outro.
- **Pergunta:** A regra deve restringir ao atendente que chamou a senha (ou Gestor)? 

### 4. [ ] Endpoints públicos (totem/painel)
- **Contexto:** `POST /api/v1/senhas` (gerar senha) e `GET /api/v1/painel` são públicos (sem token). Isso parece intencional para totem/TV.
- **Pergunta:** confirmar que devem permanecer públicos. Se sim, recomenda-se rate-limit/captcha simples no totem e CORS restrito.

### 5. [ ] Bootstrap de usuários padrão em dev (`admin/123`, `atendente/123`)
- **Contexto:** `backend/main.py` cria usuários padrão quando `SIGAT_ENV != production`. Útil para dev, mas arriscado se ambiente for mal configurado.
- **Pergunta:** manter apenas em dev com alerta explícito, ou exigir variável de opt-in?

### 6. [ ] Branding/nome do produto
- **Contexto:** README/título backend dizem "SIGAT"; login/dashboard usam marca "SRA - Sistema de Relatórios de Atendimento / STI". Há mistura de identidades.
- **Pergunta:** qual é o nome/branding oficial a preservar?

## Solicitações de revisão para o ChatGPT
- Validar prioridades dos problemas listados no `STATUS.md`.
- Definir o escopo do dashboard (item 1) antes de qualquer implementação.
- Definir política de autorização por perfil/dono para ações de senha (item 3).
- Aprovar plano de hardening mínimo de segurança (CORS por env, rate-limit, encoding, tratamento de erros).

## Riscos que exigem atenção
- Repositório é **público**: não inserir segredos nos próximos commits.
- O dashboard atual pode dar falsa impressão de integração funcional (dados simulados).
- Sem testes automatizados: qualquer correção de integração deve vir acompanhada de smoke tests.
