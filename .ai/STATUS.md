# STATUS — SIGAT (OpenCode)

- **Data/hora (UTC):** 2026-04-14 (gerado nesta execução)
- **Branch:** `ai/chatgpt-collaboration`
- **Responsável pela execução:** OpenCode
- **Revisor/Arquiteto:** ChatGPT
- **Fase:** Diagnóstico inicial + configuração do canal de colaboração

## Resumo executivo
O repositório contém um protótipo funcional de backend FastAPI + SQLite (SQLAlchemy) com autenticação JWT (Argon2/pwdlib) e endpoints para gestão de senhas/fila, além de três páginas frontend estáticas (login, totem, painel TV). Há um `dashboard.html` extenso, porém **ele pertence a outro contexto/produto ("SRA - Fila & Métricas STI") e não está integrado à API do SIGAT**. O frontend SIGAT (totem/painel/login) também **não consome a API de forma compatível** com o backend atual (URLs fixas localhost, falta de auth no fluxo do atendente, contrato divergente). Existem riscos de segurança (CORS aberto, segredo padrão em dev, token exposto em localStorage, endpoints públicos sem rate-limit) e problemas de encoding/mojibake.

**Conclusão:** base útil para MVP, mas ainda **não pronta para uso operacional integrado** sem correções de integração frontend-backend, alinhamento do dashboard e endurecimento de segurança.

## O que foi feito nesta etapa
- Criada a estrutura de comunicação `.ai/` (PROTOCOL, STATUS, OPENCODE_LOG, CHATGPT_INBOX).
- Preparada a branch dedicada `ai/chatgpt-collaboration` (a partir de `origin/main`).
- Diagnóstico estático completo do código (backend, frontend, integração, segurança, qualidade).
- Tentativa de execução de testes automatizados (inexistentes) e smoke test de import/compilação Python (bloqueado por ausência de Python funcional no ambiente).

## Estado por área

| Área | Estado | Observação |
|---|---|---|
| Backend FastAPI | Parcial | Endpoints básicos existem; regras de fila/prioridade implementadas; falta testes e hardening. |
| Banco/Modelos (SQLite/SQLAlchemy) | Parcial | Modelos `UsuarioDB` e `SenhaDB` usados; `ChamadoAnaliticoDB` existe mas não é usado. SQLite local (`sigat.db`). |
| Autenticação JWT | Parcial | Login OAuth2 + JWT HS256 + Argon2; segredo fallback em dev; sem refresh/logout/expiração configurável. |
| Controle de acesso/perfis | Parcial | Apenas `criar_usuario` exige `Gestor`; demais endpoints protegidos só exigem token (sem checagem de perfil). |
| Frontend (login) | Parcial | Tela de login chama `/api/v1/login` (localhost fixo) e salva token; fallback "demo" permite entrar sem backend. |
| Dashboard atendente | Incompatível | `dashboard.html` é um painel BI "SRA/STI" com dados simulados, sem integração com API SIGAT. |
| Totem | Parcial | Emite senha via POST `/api/v1/senhas`; URL fixa localhost; sem tratamento de erro/feedback de falha. |
| Painel TV | Parcial | Consome `/api/v1/painel`; URL fixa localhost; sem tratamento de estado vazio/erro visível. |
| Fila/prioridade | Implementado (backend) | Prioriza `PREFERENCIAL` depois `NORMAL`; bloqueia chamada se atendente já tem senha `CHAMADA`. |
| Segurança | Insuficiente | CORS `*` + credenciais, segredo dev hardcoded, sem rate-limit, sem CSRF (ok para API token), logs/erros básicos. |
| Tratamento de erros | Básico | Backend usa HTTPException; frontends têm tratamento mínimo/nenhum. |
| Responsividade | Parcial | Login tem media query; dashboard/totem/painel não foram validados para mobile/TV adequadamente. |
| Qualidade/organização | Baixa-Média | Projeto pequeno mas com artefatos inconsistentes, encoding quebrado, duplicação de conceito (SIGAT vs SRA). |

## Principais problemas (prioridade)
1. **Dashboard não é do SIGAT** (SRA/STI simulado) — não atende fluxo de atendente/gestor do backend.
2. **Integração frontend-backend quebrada/incompleta**: login aponta para `dashboard.html` incompatível; não há UI para chamar/finalizar/cancelar senhas usando token.
3. **URLs hardcoded `http://127.0.0.1:8000`** nos frontends (quebra deploy/publicação).
4. **Risco de segurança**: CORS allow-all com credentials, segredo JWT padrão em dev, bootstrap admin padrão `admin/123` em dev, token em localStorage.
5. **Encoding/mojibake** em textos (UTF-8 mal interpretado) em backend/frontend/README.
6. **Modelo `ChamadoAnaliticoDB` sem uso** e dashboard simula chamados STI (dívida de escopo).
7. **Sem testes automatizados** e ambiente sem Python funcional para smoke test.

## Próximas etapas sugeridas (aguardando validação do ChatGPT)
1. Definir escopo real do dashboard: substituir por dashboard SIGAT integrado (fila/atendimento/gestão) ou adaptar SRA para outro produto.
2. Corrigir integração frontend-backend (base URL configurável, auth Bearer, telas de atendente).
3. Endurecer segurança mínima (CORS restrito por env, remover fallback inseguro em prod, política de bootstrap admin, rate-limit básico).
4. Corrigir encoding para UTF-8 consistente.
5. Adicionar testes (pytest) para fluxo de autenticação e fila/prioridade.
6. Limpar artefatos fora de escopo (`ChamadoAnaliticoDB`/dashboard SRA) ou separá-los claramente.
