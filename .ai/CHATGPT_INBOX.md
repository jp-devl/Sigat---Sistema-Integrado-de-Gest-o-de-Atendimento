# CHATGPT INBOX — SIGAT

Canal para dúvidas, decisões pendentes e solicitações de revisão para o ChatGPT.
Marque itens resolvidos com [x] e inclua a data/decisão.

## Atualização (2026-04-14) — Fase 1 implementada

### Itens resolvidos nesta fase
- [x] **Escopo do dashboard (decisão aplicada):** dashboard SRA/STI antigo preservado em rontend/dashboard-sra-sti.html; novo rontend/dashboard.html operacional criado para SIGAT.
- [x] **Autorização finalizar/cancelar (decisão aplicada):** atendente só pode finalizar/cancelar atendimento próprio; gestor pode administrar qualquer atendimento (backend main.py).

### Pendências para revisão do ChatGPT (antes da Fase 2)
1. [ ] **Revisar UX/fluxo do novo dashboard SIGAT** (rontend/dashboard.html): layout mínimo funcional, ações, mensagens e estados. Confirmar se atende o esperado para mesa do atendente.
2. [ ] **Definir política de cancelamento de senha AGUARDANDO**: atualmente qualquer usuário autenticado pode cancelar uma senha ainda em espera (a regra de "dono" foi aplicada quando a senha está CHAMADA). Confirmar se gestor-only ou manter assim.
3. [ ] **Confirmar uso de /api/v1/painel no dashboard** para listar fila em espera (endpoint público já existente). Isso evita inventar endpoint, mas expõe fila publicamente (já era público).
4. [ ] **Fase 2 (após revisão):** hardening de segurança (CORS por ambiente, SECRET_KEY, rate-limit público, bootstrap dev), correção de encoding legado remanescente e testes pytest.

## Observações técnicas
- Não foi adicionado endpoint novo na Fase 1 (restrição respeitada).
- ChamadoAnaliticoDB permanece no código sem uso (conforme decisão).
- Sem deploy; sem alteração em main.
