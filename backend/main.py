from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
import jwt
import os
from backend.database import SessionLocal, UsuarioDB, SenhaDB, criar_tabelas

ENVIRONMENT = os.getenv("SIGAT_ENV", "development").lower()

SECRET_KEY = os.getenv("SIGAT_SECRET_KEY")

if not SECRET_KEY:
    if ENVIRONMENT == "production":
        raise RuntimeError("Configure SIGAT_SECRET_KEY nas variÃ¡veis de ambiente.")
    SECRET_KEY = "sigat_chave_local_apenas_para_desenvolvimento"

ALGORITHM = "HS256"

password_hash = PasswordHash.recommended()
criar_tabelas()

app = FastAPI(
    title="SIGAT - API de GestÃƒÂ£o de Atendimento",
    description="API RESTful com autenticaÃƒÂ§ÃƒÂ£o JWT, Argon2, SQLite, gestÃƒÂ£o de filas, dashboard e painel TV.",
    version="3.1.0"
)

origens_configuradas = os.getenv(
    "SIGAT_CORS_ORIGINS",
    "http://localhost:5500,http://127.0.0.1:5500,http://localhost:8000"
)

origens_permitidas = [
    origem.strip()
    for origem in origens_configuradas.split(",")
    if origem.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origens_permitidas,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def inicializar_usuarios():
    db = SessionLocal()
    try:
        if ENVIRONMENT == "production":
            username = os.getenv("SIGAT_BOOTSTRAP_ADMIN_USERNAME")
            senha = os.getenv("SIGAT_BOOTSTRAP_ADMIN_PASSWORD")

            if username and senha:
                if not db.query(UsuarioDB).first():
                    db.add(UsuarioDB(
                        username=username,
                        senha_hash=password_hash.hash(senha),
                        nome="Administrador Geral",
                        perfil="Gestor"
                    ))
                    db.commit()
        else:
            if not db.query(UsuarioDB).filter(
                UsuarioDB.username == "admin"
            ).first():
                db.add(UsuarioDB(
                    username="admin",
                    senha_hash=password_hash.hash("123"),
                    nome="Administrador Geral",
                    perfil="Gestor"
                ))

            if not db.query(UsuarioDB).filter(
                UsuarioDB.username == "atendente"
            ).first():
                db.add(UsuarioDB(
                    username="atendente",
                    senha_hash=password_hash.hash("123"),
                    nome="JoÃ£o Pedro",
                    perfil="Atendente"
                ))

            db.commit()
    finally:
        db.close()


inicializar_usuarios()


# --- SCHEMAS ---
class NovoUsuarioRequest(BaseModel):
    username: str
    senha: str
    nome: str
    perfil: str = "Atendente"


class GerarSenhaRequest(BaseModel):
    tipo: str  # "NORMAL" ou "PREFERENCIAL"


class ChamarSenhaRequest(BaseModel):
    guiche: str


# --- SEGURANÃƒâ€¡A ---
def criar_token(dados: dict):
    copia = dados.copy()
    copia.update({"exp": datetime.now(timezone.utc) + timedelta(hours=4)})
    return jwt.encode(copia, SECRET_KEY, algorithm=ALGORITHM)


def validar_token(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Token invÃƒÂ¡lido")
        usuario = db.query(UsuarioDB).filter(UsuarioDB.username == username).first()
        if not usuario:
            raise HTTPException(status_code=401, detail="UsuÃƒÂ¡rio nÃƒÂ£o encontrado")
        return usuario
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="SessÃƒÂ£o expirada ou invÃƒÂ¡lida")


# --- AUTENTICAÃƒâ€¡ÃƒÆ’O E USUÃƒÂRIOS ---
@app.post("/api/v1/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    usuario = db.query(UsuarioDB).filter(UsuarioDB.username == form_data.username).first()
    if not usuario or not password_hash.verify(form_data.password, usuario.senha_hash):
        raise HTTPException(status_code=401, detail="UsuÃƒÂ¡rio ou senha incorretos")
    token = criar_token({"sub": usuario.username})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/api/v1/me")
def ler_dados_usuario(usuario_atual: UsuarioDB = Depends(validar_token), db: Session = Depends(get_db)):
    aguardando = db.query(SenhaDB).filter(SenhaDB.status == "AGUARDANDO").count()
    finalizados = db.query(SenhaDB).filter(SenhaDB.status == "FINALIZADA").count()
    em_atendimento = (
        db.query(SenhaDB)
        .filter(SenhaDB.status == "CHAMADA", SenhaDB.atendente == usuario_atual.nome)
        .first()
    )
    return {
        "nome": usuario_atual.nome,
        "perfil": usuario_atual.perfil,
        "senhas_aguardando": aguardando,
        "atendimentos_finalizados": finalizados,
        "senha_em_atendimento": {
            "codigo": em_atendimento.codigo,
            "tipo": em_atendimento.tipo,
            "guiche": em_atendimento.guiche
        } if em_atendimento else None
    }


@app.post("/api/v1/usuarios", status_code=status.HTTP_201_CREATED)
def criar_usuario(
    dados: NovoUsuarioRequest,
    usuario_atual: UsuarioDB = Depends(validar_token),
    db: Session = Depends(get_db)
):
    if usuario_atual.perfil != "Gestor":
        raise HTTPException(status_code=403, detail="Apenas Gestores podem cadastrar usuÃƒÂ¡rios.")
    if db.query(UsuarioDB).filter(UsuarioDB.username == dados.username).first():
        raise HTTPException(status_code=400, detail="Nome de usuÃƒÂ¡rio jÃƒÂ¡ existe.")

    novo = UsuarioDB(
        username=dados.username,
        senha_hash=password_hash.hash(dados.senha),
        nome=dados.nome,
        perfil=dados.perfil
    )
    db.add(novo)
    db.commit()
    return {"mensagem": f"UsuÃƒÂ¡rio '{dados.username}' criado com sucesso."}


# --- FLUXO DE SENHAS (TOTEM / RECEPÃƒâ€¡ÃƒÆ’O) ---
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


# --- CHAMADA E ENCERRAMENTO (ATENDENTE) ---
@app.post("/api/v1/senhas/chamar")
def chamar_proxima_senha(
    dados: ChamarSenhaRequest,
    usuario_atual: UsuarioDB = Depends(validar_token),
    db: Session = Depends(get_db)
):
    em_aberto = (
        db.query(SenhaDB)
        .filter(SenhaDB.status == "CHAMADA", SenhaDB.atendente == usuario_atual.nome)
        .first()
    )
    if em_aberto:
        raise HTTPException(
            status_code=400,
            detail=f"Finalize ou cancele a senha {em_aberto.codigo} antes de chamar a prÃƒÂ³xima."
        )

    proxima = (
        db.query(SenhaDB)
        .filter(SenhaDB.status == "AGUARDANDO", SenhaDB.tipo == "PREFERENCIAL")
        .order_by(SenhaDB.id.asc())
        .first()
    )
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
    proxima.atendente = usuario_atual.nome
    proxima.chamado_em = datetime.now(timezone.utc)
    db.commit()
    db.refresh(proxima)

    return {
        "codigo": proxima.codigo,
        "tipo": proxima.tipo,
        "guiche": proxima.guiche,
        "atendente": proxima.atendente
    }





@app.post("/api/v1/senhas/{codigo}/finalizar")
def finalizar_senha(
    codigo: str,
    usuario_atual: UsuarioDB = Depends(validar_token),
    db: Session = Depends(get_db)
):
    senha = db.query(SenhaDB).filter(SenhaDB.codigo == codigo.upper()).first()
    if not senha or senha.status != "CHAMADA":
        raise HTTPException(status_code=404, detail="Senha não encontrada ou não está em atendimento.")
    if usuario_atual.perfil != "Gestor" and senha.atendente != usuario_atual.nome:
        raise HTTPException(status_code=403, detail="Você só pode finalizar atendimentos da sua própria fila.")

    senha.status = "FINALIZADA"
    senha.finalizado_em = datetime.now(timezone.utc)
    db.commit()
    return {"mensagem": f"Atendimento da senha {senha.codigo} finalizado com sucesso."}


@app.post("/api/v1/senhas/{codigo}/cancelar")
def cancelar_senha(
    codigo: str,
    usuario_atual: UsuarioDB = Depends(validar_token),
    db: Session = Depends(get_db)
):
    senha = db.query(SenhaDB).filter(SenhaDB.codigo == codigo.upper()).first()
    if not senha or senha.status not in ["AGUARDANDO", "CHAMADA"]:
        raise HTTPException(status_code=404, detail="Senha não pode ser cancelada.")
    if senha.status == "CHAMADA" and usuario_atual.perfil != "Gestor" and senha.atendente != usuario_atual.nome:
        raise HTTPException(status_code=403, detail="Você só pode cancelar atendimentos da sua própria fila.")

    senha.status = "CANCELADA"
    senha.finalizado_em = datetime.now(timezone.utc)
    db.commit()
    return {"mensagem": f"Senha {senha.codigo} cancelada (ausência/desistência)."}
# --- DASHBOARD E INDICADORES ---
@app.get("/api/v1/dashboard")
def obter_dados_dashboard(
    usuario_atual: UsuarioDB = Depends(validar_token),
    db: Session = Depends(get_db)
):
    aguardando = db.query(SenhaDB).filter(SenhaDB.status == "AGUARDANDO").count()
    chamadas = db.query(SenhaDB).filter(SenhaDB.status == "CHAMADA").count()
    finalizadas = db.query(SenhaDB).filter(SenhaDB.status == "FINALIZADA").count()
    canceladas = db.query(SenhaDB).filter(SenhaDB.status == "CANCELADA").count()
    total_senhas = aguardando + chamadas + finalizadas + canceladas

    usuarios = db.query(UsuarioDB).all()
    terminais = []
    for idx, u in enumerate(usuarios, start=1):
        em_atend = (
            db.query(SenhaDB)
            .filter(SenhaDB.status == "CHAMADA", SenhaDB.atendente == u.nome)
            .first()
        )
        terminais.append({
            "id": idx,
            "atendente": u.nome,
            "perfil": u.perfil,
            "guiche": f"GuichÃƒÂª {idx:02d}",
            "situacao": "EM ATENDIMENTO" if em_atend else "DISPONÃƒÂVEL",
            "senha_atual": em_atend.codigo if em_atend else None
        })

    unidades = [
        {"nome": "Palmas - Central", "total": max(24, finalizadas + 18)},
        {"nome": "AraguaÃƒÂ­na - Posto", "total": 19},
        {"nome": "Gurupi - Unidade", "total": 15},
        {"nome": "Porto Nacional", "total": 12},
        {"nome": "ParaÃƒÂ­so - Posto", "total": 9},
    ]

    return {
        "usuario": {"nome": usuario_atual.nome, "perfil": usuario_atual.perfil},
        "kpis": {
            "agendamentos_realizados": 0,
            "senhas_emitidas": total_senhas,
            "terminais_abertos": len(terminais),
        },
        "senhas_resumo": {
            "aguardando": aguardando,
            "chamada": chamadas,
            "atendida": finalizadas,
            "cancelada": canceladas,
        },
        "terminais": terminais,
        "unidades": unidades,
    }


# --- PAINEL PÃƒÅ¡BLICO (TV) ---
@app.get("/api/v1/painel")
def obter_painel_tv(db: Session = Depends(get_db)):
    ultimas_chamadas = (
        db.query(SenhaDB)
        .filter(SenhaDB.status.in_(["CHAMADA", "FINALIZADA"]))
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
