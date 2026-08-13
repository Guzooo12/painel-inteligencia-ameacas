from fastapi import FastAPI

from app.core.config import get_settings


get_settings()

app = FastAPI(
    title="Painel de Inteligência de Ameaças",
    description="API para consulta de indicadores de ameaça e histórico local.",
    version="0.1.0",
)


@app.get("/health", tags=["Saúde"])
def verificar_saude() -> dict[str, str]:
    """Confirma que a aplicação iniciou e consegue responder."""

    return {"status": "ok"}
