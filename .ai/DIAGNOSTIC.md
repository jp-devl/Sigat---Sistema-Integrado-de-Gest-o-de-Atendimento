# DIAGNÓSTICO TÉCNICO — SIGAT

**Data:** 2026-04-14  
**Branch analisada:** `ai/chatgpt-collaboration` (base `origin/main`, commit `c2987c6`)  
**Escopo:** diagnóstico estático, sem alterações funcionais.

## 1. Arquitetura encontrada

### Visão geral
- **Tipo:** aplicação web simples (monorepo leve) com backend API + frontend estático.
- **Backend:** Python / FastAPI (`backend/main.py`), servido por Uvicorn.
- **Banco:** SQLite local (`sigat.db`) via SQLAlchemy ORM (`backend/database.py`). Suporte potencial a PostgreSQL por troca de `DATABASE_URL` (há normalização `postgres://` -> `postgresql://` e dependência `psycopg2-binary`).
- **Auth:** OAuth2 Password flow (`/api/v1/login`) + JWT HS256 (`PyJWT`) + hash de senha Argon2 via `pwdlib`.
- **Frontend:** HTML/CSS/JS estático em `frontend/` (sem framework/build). `index.html` na raiz redireciona para `frontend/index.html`.
- **Deploy (indícios):** README menciona Render/GitHub Pages; existem `requirements.txt` e `index.html` de redirecionamento.

### Estrutura
```
/ (repo)
├── .gitignore
├── README.md
├── index.html                 # redirect para frontend/index.html
├── backend/
│   ├── database.py            # engine/session/modelos SQLAlchemy
│   ├── main.py                # FastAPI app + endpoints + auth + regras
│   └── requirements.txt
└── frontend/
    ├── index.html             # login (marca SRA)
    ├── dashboard.html         # painel BI "SRA/STI" (simulado, não integrado)
    ├── totem.html             # emissão de senha
    ├── painel.html            # painel TV
    └── logo-sra.png
```

### Componentes backend
- `get_db()`: sessão por request.
- `inicializar_usuarios()`: bootstrap admin (prod via env) ou usuários padrão dev.
- Modelos: `UsuarioDB`, `SenhaDB`, `ChamadoAnaliticoDB`.
- Schemas Pydantic: `NovoUsuarioRequest`, `GerarSenhaRequest`, `ChamarSenhaRequest`.

### Fluxo pretendido (inferido)
1. Totem gera senha (`POST /api/v1/senhas`).
2. Atendente faz login (`POST /api/v1/login`) e recebe JWT.
3. Dashboard/mesa chama próxima senha (`POST /api/v1/senhas/chamar`) e finaliza/cancela.
4. Painel TV consulta estado (`GET /api/v1/painel`).

## 2. Funcionalidades existentes

### Backend (implementado)
- Login JWT (`POST /api/v1/login`).
- Dados do usuário autenticado + resumo (`GET /api/v1/me`).
- Cadastro de usuário por Gestor (`POST /api/v1/usuarios`).
- Emissão de senha normal/preferencial com código sequencial por tipo (`POST /api/v1/senhas`).
- Chamada da próxima senha com prioridade PREFERENCIAL > NORMAL (`POST /api/v1/senhas/chamar`).
- Bloqueio de nova chamada se atendente já possui senha `CHAMADA`.
- Finalização de senha (`POST /api/v1/senhas/{codigo}/finalizar`).
- Cancelamento de senha (`POST /api/v1/senhas/{codigo}/cancelar`).
- Dashboard agregado (`GET /api/v1/dashboard`) com KPIs/terminais/unidades.
- Painel TV (`GET /api/v1/painel`) com atual/histórico/aguardando.
- CORS configurável por env (`SIGAT_CORS_ORIGINS`).
- Criação automática de tabelas no startup/import.

### Frontend (implementado)
- **Login (`frontend/index.html`)**: formulário, chamada de login, armazenamento de token em `localStorage`, redirect para `dashboard.html`; fallback demo quando fetch falha.
- **Totem (`frontend/totem.html`)**: botões Normal/Preferencial, exibe senha emitida.
- **Painel TV (`frontend/painel.html`)**: polling a cada 3s, mostra senha atual/guichê/histórico.
- **Dashboard (`frontend/dashboard.html`)**: UI rica de BI (ECharts, filtros, cards, modal, simulação de chamados) — **não integrada ao backend SIGAT**.

## 3. Problemas identificados

### Críticos / alto impacto
1. **Dashboard desconectado do SIGAT (incompatibilidade funcional).**
   - `frontend/dashboard.html` é "SRA - Fila & Métricas STI" com dados mockados em JS; não há chamadas à API, não usa token, não opera fila.
   - Login redireciona para esse dashboard, deixando o fluxo de atendente sem UI real.

2. **Integração frontend-backend incompleta.**
   - Não existe tela/UI para: chamar próxima senha, finalizar, cancelar, listar fila operacional com ações.
   - `GET /api/v1/me` e `/api/v1/dashboard` não são consumidos pelo frontend.
   - Totem/painel não tratam erros de rede/HTTP.

3. **URLs hardcoded para localhost.**
   - `frontend/index.html`, `totem.html`, `painel.html` usam `http://127.0.0.1:8000/api/v1`.
   - Quebra deploy (GitHub Pages/Render/outro host) e exige edição manual.

### Segurança
4. **CORS permissivo com credenciais.**
   - `allow_origins=["*"]` (default) + `allow_credentials=True`. Em ambientes reais isso é inseguro e pode ser incompatível com browsers.

5. **Segredo JWT fallback em dev hardcoded.**
   - `SECRET_KEY` default: `"sigat_chave_local_apenas_para_desenvolvimento"`.
   - Se `SIGAT_ENV` for mal configurado, risco de tokens previsíveis.

6. **Bootstrap de credenciais padrão em dev.**
   - `admin/123` e `atendente/123` criados automaticamente fora de produção.
   - Útil para dev, mas perigoso por configuração incorreta.

7. **Token em `localStorage`.**
   - Padrão comum, mas vulnerável a XSS. Para app interno pode ser aceitável com mitigação; requer consciência.

8. **Endpoints públicos sem proteção anti-abuso.**
   - `POST /api/v1/senhas` e `GET /api/v1/painel` são públicos (possivelmente intencional). Sem rate-limit.

9. **Autorização insuficiente em ações de senha.**
   - `finalizar/cancelar` exigem usuário autenticado, mas não validam se a senha pertence ao atendente atual (nem perfil Gestor). Qualquer usuário logado pode atuar em senha alheia.

10. **Endpoint `/api/v1/dashboard` vaza dados operacionais para qualquer autenticado.**
    - Lista usuários/terminais/situação. Pode ser aceitável, mas precisa ser decisão explícita.

### Dados/modelagem
11. **`ChamadoAnaliticoDB` órfão.**
    - Modelo definido, sem endpoint/uso. Aumenta confusão de domínio (SIGAT x STI/SRA).

12. **Sequência de senha por contagem (`count + 1`).**
    - Pode colidir sob concorrência ou após exclusões/manipulações; também gera códigos repetíveis por tipo sem considerar dia/turno.
    - Para baixo volume pode funcionar, mas é frágil.

13. **`criado_em/chamado_em/finalizado_em` usam `datetime.now(timezone.utc)` mas coluna `DateTime` sem timezone explícito.**
    - Pode gerar inconsistências de comparação/serialização dependendo do driver.

14. **Campos de senha sem restrição/índice de status composto.**
    - Para escala pequena ok; para crescimento, faltam índices por status/tipo.

### Qualidade/consistência
15. **Mojibake/encoding quebrado** em textos (backend, frontend, README) — ex.: `GestA�o`, `usuA�rio`, `A�`.
16. **Mistura de identidade de produto**: SIGAT vs SRA/STI.
17. **README truncado/incompleto** (termina no meio de instruções).
18. **`index.html` raiz com texto corrompido** ("Fila & MActricas STI").
19. **Sem testes automatizados** (pytest/unittest) e sem scripts de lint/format.
20. **`criar_tabelas()` executado em import** (efeito colateral no import de módulo).
21. **Sem migrações** (Alembic). Mudanças futuras de schema serão manuais.
22. **Dashboard retorna unidades hardcoded** (`Palmas - Central`, etc.) com valores fictícios.

## 4. Melhorias recomendadas

### Prioridade P0 (corrigir antes de evoluir)
- Definir e implementar dashboard SIGAT real (ou separar produtos SRA/SIGAT).
- Criar fluxo de atendente no frontend: login -> painel operacional -> chamar/finalizar/cancelar.
- Parametrizar base URL da API (ex.: `window.API_BASE`/meta/env de build simples).
- Corrigir encoding para UTF-8 em todos os arquivos texto.
- Restringir CORS por ambiente (lista explícita em prod; `*` apenas dev local se necessário, sem credentials).

### Prioridade P1 (segurança/robustez)
- Exigir `SIGAT_SECRET_KEY` forte também fora de prod ou falhar com mensagem clara.
- Adicionar rate-limit básico em endpoints públicos.
- Validar autorização por dono/gestor em finalizar/cancelar.
- Melhorar geração de código de senha (sequência atômica por dia/tipo ou tabela de contador).
- Padronizar tratamento de erros no frontend (mensagens visíveis, loading, timeout).

### Prioridade P2 (qualidade)
- Adicionar testes pytest para: login, criação de usuário gestor, emissão de senha, prioridade, bloqueio de chamada, finalizar/cancelar.
- Remover/arquivar `ChamadoAnaliticoDB` se fora de escopo.
- Ajustar README (setup, env vars, fluxo real, deploy).
- Adicionar lint/format (ruff/black) e pre-commit simples.
- Avaliar migração para Alembic quando schema estabilizar.

## 5. Riscos técnicos

| Risco | Severidade | Mitigação |
|---|---|---|
| Operação de atendimento impossível pela UI atual | Alta | Implementar dashboard operacional integrado |
| Exposição por CORS/segredo padrão | Alta | Endurecer config por ambiente |
| Conflito de identidade SIGAT x SRA/STI | Média/Alta | Definição de produto e limpeza de artefatos |
| Colisão de código de senha sob concorrência | Média | Sequência transacional/contador |
| Regressões sem testes | Média | Adicionar pytest mínimo |
| Encoding corrompido afeta UX/confiança | Média | Normalizar UTF-8 |
| Deploy quebrado por URL localhost fixa | Alta | Base URL configurável |

## 6. Resultado dos testes

- **Testes automatizados:** não encontrados no repositório.
- **Smoke test backend (import/app):** não executado — Python não funcional no ambiente (`python/py/python3` indisponíveis).
- **Validação estática:** concluída por inspeção de código e mapeamento de endpoints/fluxos.
- **Git status:** limpo antes da criação dos arquivos `.ai/`.

## 7. Próximas etapas sugeridas (ordem recomendada)
1. **ChatGPT define escopo do dashboard** (SIGAT operacional vs BI SRA) — decisão bloqueante.
2. Criar dashboard operacional mínimo integrado à API (atendente/gestor).
3. Introduzir `API_BASE` configurável nos frontends.
4. Corrigir encoding + branding.
5. Endurecer segurança (CORS, secret, autorização por dono/gestor, rate-limit).
6. Adicionar testes pytest do fluxo de fila.
7. Atualizar README e publicar release técnica.
