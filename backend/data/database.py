"""Conexión a PostgreSQL con SQLAlchemy y creación de las tablas."""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from config import settings
from data.tables import Base


def build_engine(url: str = settings.database_url):
    """Crea el motor de base de datos para la URL indicada."""

    return create_engine(url, pool_pre_ping=True)


engine = build_engine()
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def init_db(bind=engine) -> None:
    """Crea las tablas que aún no existan (equivalente a los CREATE TABLE IF NOT EXISTS)."""

    Base.metadata.create_all(bind)


def get_session() -> Iterator[Session]:
    """Dependencia de FastAPI: abre una sesión por petición y la cierra al terminar."""

    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
