from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


configuracoes = get_settings()
argumentos_conexao = (
    {"check_same_thread": False}
    if configuracoes.banco_url.startswith("sqlite")
    else {}
)
engine = create_engine(configuracoes.banco_url, connect_args=argumentos_conexao)
SessaoLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def criar_tabelas() -> None:
    """Cria as tabelas que ainda não existem no banco local."""

    from app.models import consulta  # noqa: F401

    Base.metadata.create_all(bind=engine)


def obter_sessao() -> Generator[Session, None, None]:
    """Fornece uma sessão por requisição e garante seu fechamento."""

    with SessaoLocal() as sessao:
        yield sessao

