# \# SIGAT - Sistema Integrado de Gestão de Atendimento

# 

# Sistema web completo para gerenciamento de filas, emissão de senhas, chamada por guichê e painel público de TV, desenvolvido com \*\*Python (FastAPI)\*\*, \*\*SQLite (SQLAlchemy)\*\* e \*\*HTML/CSS/JavaScript\*\*.

# 

# \## Funcionalidades

# \- \*\*Autenticação e Segurança:\*\* Login via OAuth2 + JWT com senhas criptografadas em \*\*Argon2\*\* (`pwdlib`) e controle de acesso por perfil (`Gestor` e `Atendente`).

# \- \*\*Totem de Autoatendimento (`frontend/totem.html`):\*\* Emissão de senhas \*\*Normal (`N001`)\*\* e \*\*Preferencial (`P001`)\*\*.

# \- \*\*Fila com Prioridade:\*\* Chamada automática priorizando senhas preferenciais antes das normais, bloqueando novas chamadas enquanto houver atendimento em aberto no guichê.

# \- \*\*Mesa do Atendente (`frontend/dashboard.html`):\*\* Chamada, finalização e cancelamento de senhas, além de cadastro de novos operadores pelo Gestor.

# \- \*\*Painel Público TV (`frontend/painel.html`):\*\* Exibição em tempo real da senha atual, guichê e histórico das últimas chamadas.

# 

# \## Como Executar

# 1\. Crie e ative o ambiente virtual:

# &#x20;  ```powershell

# &#x20;  py -m venv venv

# &#x20;  .\\venv\\Scripts\\Activate.ps1

