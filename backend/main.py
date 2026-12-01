from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
import jwt

SECRET_KEY = "sigat_chave_secreta_desenvolvimento_mude_em_producao"
ALGORITHM = "HS256"

app = FastAPI(
    title="SIGAT - API de Gestão de Atendimento",
    description="Sistema Integrado de Gestão de Atendimento via API RESTful",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login")

# Simulação de banco de dados em memória
USUARIOS_DB = {
    "admin": {"username": "admin", "senha": "123", "nome": "Administrador Geral", "perfil": "Gestor"},
    "atendente": {"username": "atendente", "senha": "123", "nome": "João Pedro", "perfil": "Atendente"}
}

def criar_token(dados: dict):
    copia = dados.copy()
    copia.update({"exp": datetime.now(timezone.utc) + timedelta(hours=2)})
    return jwt.encode(copia, SECRET_KEY, algorithm=ALGORITHM)

def validar_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None or username not in USUARIOS_DB:
            raise HTTPException(status_code=401, detail="Token inválido")
        return USUARIOS_DB[username]
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Sessão expirada ou inválida")

@app.post("/api/v1/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    usuario = USUARIOS_DB.get(form_data.username)
    if not usuario or usuario["senha"] != form_data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos",
        )
    token = criar_token({"sub": usuario["username"]})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/api/v1/me")
def ler_dados_usuario(usuario_atual: dict = Depends(validar_token)):
    return {
        "nome": usuario_atual["nome"],
        "perfil": usuario_atual["perfil"],
        "senhas_aguardando": 14,
        "atendimentos_hoje": 42
    }