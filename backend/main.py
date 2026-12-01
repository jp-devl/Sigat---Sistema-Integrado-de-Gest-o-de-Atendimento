from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
import jwt

from backend.database import SessionLocal, SenhaDB, criar_tabelas

SECRET_KEY = "sigat_chave_secreta_desenvolvimento_mude_em_producao"
ALGORITHM = "HS256"

criar_tabelas()

app = FastAPI(
    title="SIGAT - API de Gestão de Atendimento",
    description="Sistema Integrado de Gestão de Atendimento com SQLite e Painel TV",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login")

USUARIOS_DB = {
    "admin": {"username": "admin", "senha": "123", "nome": "Administrador Geral", "perfil": "Gestor"},
    "atendente": {"username": "atendente", "senha": "123", "nome": "João Pedro", "perfil": "Atendente"}
}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class GerarSenhaRequest(BaseModel):
    tipo: str  # "NORMAL" ou "PREFERENCIAL"

class ChamarSenhaRequest(BaseModel):
    guiche: str

def criar_token(dados: dict):
    copia = dados.copy()
    copia.update({"exp": datetime.now(timezone.utc) + timedelta(hours=4)})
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

# --- AUTENTICAÇÃO ---
@app.post("/api/v1/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    usuario = USUARIOS_DB.get(form_data.username)
    if not usuario or usuario["senha"] != form_data.password:
        raise HTTPException(status_code=401, detail="Usuário ou senha incorretos")
    token = criar_token({"sub": usuario["username"]})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/api/v1/me")
def ler_dados_usuario(usuario_atual: dict = Depends(validar_token), db: Session = Depends(get_db)):
    aguardando = db.query(SenhaDB).filter(SenhaDB.status == "AGUARDANDO").count()
    atendidos = db.query(SenhaDB).filter(SenhaDB.status.in_(["CHAMADA", "FINALIZADA"])).count()
    return {
        "nome": usuario_atual["nome"],
        "perfil": usuario_atual["perfil"],
        "senhas_aguardando": aguardando,
        "atendimentos_hoje": atendidos
    }

# --- FLUXO DE SENHAS (TOTEM / RECEPÇÃO) ---
@app.post("/api/v1/senhas")
def gerar_senha(dados: GerarSenhaRequest, db: Session = Depends(get_db)):
    tipo = dados.tipo.upper()
    if tipo not in ["NORMAL", "PREFERENCIAL"]:
        raise HTTPException(status_code=400, detail="Tipo deve ser NORMAL ou PREFERENCIAL")
    
    prefixo = "P" if tipo == "PREFERENCIAL" else "N"
    total_tipo = db.query(SenhaDB).filter(SenhaDB.tipo == tipo).count() + 1
    codigo = f"{prefixo}{total_tipo:03d}"

    nova_senha = SenhaDB(codigo=codigo, tipo=tipo, status="AGUARDANDO")
    db.add(nova_senha)
    db.commit()
    db.refresh(nova_senha)
    return {"codigo": nova_senha.codigo, "tipo": nova_senha.tipo, "status": nova_senha.status}

# --- CHAMADA DE SENHAS (ATENDENTE) ---
@app.post("/api/v1/senhas/chamar")
def chamar_proxima_senha(
    dados: ChamarSenhaRequest,
    usuario_atual: dict = Depends(validar_token),
    db: Session = Depends(get_db)
):
    # Prioridade: busca primeiro uma senha PREFERENCIAL aguardando
    proxima = (
        db.query(SenhaDB)
        .filter(SenhaDB.status == "AGUARDANDO", SenhaDB.tipo == "PREFERENCIAL")
        .order_by(SenhaDB.id.asc())
        .first()
    )
    # Se não houver preferencial, busca a próxima NORMAL
    if not proxima:
        proxima = (
            db.query(SenhaDB)
            .filter(SenhaDB.status == "AGUARDANDO", SenhaDB.tipo == "NORMAL")
            .order_by(SenhaDB.id.asc())
            .first()
        )
    
    if not proxima:
        raise HTTPException(status_code=404, detail="Nenhuma senha aguardando na fila.")

    proxima.status = "CHAMADA"
    proxima.guiche = dados.guiche
    proxima.atendente = usuario_atual["nome"]
    proxima.chamado_em = datetime.now(timezone.utc)
    db.commit()
    db.refresh(proxima)

    return {
        "codigo": proxima.codigo,
        "tipo": proxima.tipo,
        "guiche": proxima.guiche,
        "atendente": proxima.atendente
    }

# --- PAINEL PÚBLICO (TV) ---
@app.get("/api/v1/painel")
def obter_painel_tv(db: Session = Depends(get_db)):
    ultimas_chamadas = (
        db.query(SenhaDB)
        .filter(SenhaDB.status == "CHAMADA")
        .order_by(SenhaDB.chamado_em.desc())
        .limit(5)
        .all()
    )
    fila_espera = (
        db.query(SenhaDB)
        .filter(SenhaDB.status == "AGUARDANDO")
        .order_by(SenhaDB.id.asc())
        .all()
    )
    return {
        "atual": ultimas_chamadas[0] if ultimas_chamadas else None,
        "historico": ultimas_chamadas[1:],
        "aguardando": [{"codigo": s.codigo, "tipo": s.tipo} for s in fila_espera]
    }