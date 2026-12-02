import os
from datetime import datetime, timezone

from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker


SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./sigat.db"
)

# Alguns provedores fornecem a URL no formato postgres://.
# O SQLAlchemy utiliza postgresql://.
if SQLALCHEMY_DATABASE_URL.startswith("postgres://"):
    SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace(
        "postgres://",
        "postgresql://",
        1
    )

# SQLite precisa desta opção; PostgreSQL não.
connect_args = (
    {"check_same_thread": False}
    if SQLALCHEMY_DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args=connect_args
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


class UsuarioDB(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    senha_hash = Column(String)
    nome = Column(String)
    perfil = Column(String)  # "Gestor" ou "Atendente"


class ChamadoAnaliticoDB(Base):
    __tablename__ = "chamados_analiticos"

    id = Column(Integer, primary_key=True, index=True)
    protocolo = Column(String, unique=True, index=True)
    assunto = Column(String)
    setor = Column(String, index=True)
    tecnico = Column(String, index=True)
    categoria = Column(String, default="Suporte Geral")
    status = Column(String, default="ABERTO")
    data_abertura = Column(
        String,
        default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d")
    )


class SenhaDB(Base):
    __tablename__ = "senhas"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String, unique=True, index=True)
    tipo = Column(String)
    status = Column(String, default="AGUARDANDO")
    guiche = Column(String, nullable=True)
    atendente = Column(String, nullable=True)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    chamado_em = Column(DateTime, nullable=True)
    finalizado_em = Column(DateTime, nullable=True)


def criar_tabelas():
    Base.metadata.create_all(bind=engine)
