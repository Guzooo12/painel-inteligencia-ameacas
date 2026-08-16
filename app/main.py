from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.consultas import rotas as rotas_consultas
from app.api.paginas import rotas as rotas_paginas
from app.banco import criar_tabelas
from app.core.config import get_settings
from app.core.erros import ErroAplicacao


get_settings()


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    criar_tabelas()
    yield


app = FastAPI(
    title="Painel de Inteligência de Ameaças",
    description="API para consulta de indicadores de ameaça e histórico local.",
    version="0.1.0",
    lifespan=ciclo_de_vida,
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(rotas_paginas)
app.include_router(rotas_consultas)


@app.exception_handler(ErroAplicacao)
async def tratar_erro_conhecido(_, erro: ErroAplicacao) -> JSONResponse:
    return JSONResponse(
        status_code=erro.codigo_http,
        content={"detail": erro.mensagem},
    )


@app.get("/health", tags=["Saúde"])
def verificar_saude() -> dict[str, str]:
    """Confirma que a aplicação iniciou e consegue responder."""

    return {"status": "ok"}
