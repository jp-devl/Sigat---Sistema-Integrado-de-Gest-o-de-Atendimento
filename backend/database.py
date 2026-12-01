from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./sigat.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class UsuarioDB(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    senha_hash = Column(String)
    nome = Column(String)
    perfil = Column(String)  # "Gestor" ou "Atendente"


class SenhaDB(Base):
    __tablename__ = "senhas"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String, unique=True, index=True)      # Ex: N001, P001
    tipo = Column(String)                                 # NORMAL ou PREFERENCIAL
    status = Column(String, default="AGUARDANDO")         # AGUARDANDO, CHAMADA, FINALIZADA, CANCELADA
    guiche = Column(String, nullable=True)
    atendente = Column(String, nullable=True)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    chamado_em = Column(DateTime, nullable=True)
    finalizado_em = Column(DateTime, nullable=True)


def criar_tabelas():
    Base.metadata.create_all(bind=engine)