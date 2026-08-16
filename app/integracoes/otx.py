from urllib.parse import quote

import httpx

from app.core.config import Settings
from app.core.erros import (
    AutenticacaoOTXInvalida,
    LimiteOTXAtingido,
    OTXIndisponivel,
    RespostaOTXInvalida,
    TempoLimiteOTX,
)


class ClienteOTX:
    """Realiza consultas HTTP na API do AlienVault OTX."""

    def __init__(self, configuracoes: Settings) -> None:
        self.url_base = configuracoes.otx_url_base.rstrip("/")
        self.timeout = configuracoes.otx_timeout_segundos
        self.headers = {
            "X-OTX-API-KEY": configuracoes.otx_api_key.get_secret_value(),
            "Accept": "application/json",
        }

    def consultar(self, tipo_otx: str, indicador: str) -> dict:
        tipo_seguro = quote(tipo_otx, safe="")
        indicador_seguro = quote(indicador, safe="")
        url = f"{self.url_base}/api/v1/indicators/{tipo_seguro}/{indicador_seguro}/general"

        try:
            with httpx.Client(timeout=self.timeout, headers=self.headers) as cliente:
                resposta = cliente.get(url)
        except httpx.TimeoutException as erro:
            raise TempoLimiteOTX() from erro
        except httpx.RequestError as erro:
            raise OTXIndisponivel() from erro

        if resposta.status_code in {401, 403}:
            raise AutenticacaoOTXInvalida()
        if resposta.status_code == 429:
            raise LimiteOTXAtingido()
        if resposta.status_code >= 500:
            raise OTXIndisponivel()
        if resposta.status_code != 200:
            raise RespostaOTXInvalida(
                f"O OTX retornou o código HTTP {resposta.status_code}."
            )

        try:
            dados = resposta.json()
        except ValueError as erro:
            raise RespostaOTXInvalida() from erro

        if not isinstance(dados, dict) or "pulse_info" not in dados:
            raise RespostaOTXInvalida()
        return dados

