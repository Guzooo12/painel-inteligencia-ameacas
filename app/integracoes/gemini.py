import httpx

from app.core.config import Settings
from app.core.erros import (
    IAIndisponivel,
    IANaoConfigurada,
    RespostaIAInvalida,
)


class ClienteGemini:
    """Envia uma instrução de texto para a API do Gemini."""

    def __init__(
        self,
        configuracoes: Settings,
        transporte: httpx.BaseTransport | None = None,
    ) -> None:
        if (
            configuracoes.gemini_api_key is None
            or not configuracoes.gemini_api_key.get_secret_value().strip()
        ):
            raise IANaoConfigurada()

        self.modelo = configuracoes.gemini_modelo
        self.modelo_alternativo = configuracoes.gemini_modelo_alternativo
        self.timeout = configuracoes.gemini_timeout_segundos
        self.url_base = configuracoes.gemini_url_base.rstrip("/")
        self.transporte = transporte
        self.headers = {
            "x-goog-api-key": configuracoes.gemini_api_key.get_secret_value(),
            "Content-Type": "application/json",
        }

    def gerar_texto(self, instrucao: str) -> str:
        corpo = {
            "system_instruction": {
                "parts": [{"text": _INSTRUCAO_SISTEMA}],
            },
            "contents": [{"parts": [{"text": instrucao}]}],
            "generationConfig": {
                "maxOutputTokens": 800,
                "thinkingConfig": {"thinkingLevel": "low"},
            },
        }

        resposta = self._enviar(self.modelo, corpo)
        if self._precisa_modelo_alternativo(resposta) and self.modelo_alternativo != self.modelo:
            resposta = self._enviar(self.modelo_alternativo, corpo)
            if resposta.status_code == 200:
                self.modelo = self.modelo_alternativo

        if resposta.status_code != 200:
            raise IAIndisponivel(
                f"O serviço de resumo retornou o código HTTP {resposta.status_code}."
            )

        try:
            dados = resposta.json()
            if dados["candidates"][0].get("finishReason") == "MAX_TOKENS":
                raise RespostaIAInvalida(
                    "O serviço de resumo não conseguiu concluir o briefing."
                )
            texto = dados["candidates"][0]["content"]["parts"][0]["text"]
        except (ValueError, KeyError, IndexError, TypeError) as erro:
            raise RespostaIAInvalida() from erro

        texto_limpo = str(texto).strip()
        if not texto_limpo:
            raise RespostaIAInvalida()
        return texto_limpo

    def _enviar(self, modelo: str, corpo: dict) -> httpx.Response:
        url = f"{self.url_base}/v1beta/models/{modelo}:generateContent"
        try:
            with httpx.Client(
                timeout=self.timeout,
                headers=self.headers,
                transport=self.transporte,
            ) as cliente:
                return cliente.post(url, json=corpo)
        except (httpx.TimeoutException, httpx.RequestError) as erro:
            raise IAIndisponivel() from erro

    @staticmethod
    def _precisa_modelo_alternativo(resposta: httpx.Response) -> bool:
        if resposta.status_code == 503:
            return True
        if resposta.status_code != 200:
            return False
        try:
            return resposta.json()["candidates"][0].get("finishReason") == "MAX_TOKENS"
        except (ValueError, KeyError, IndexError, TypeError):
            return False


_INSTRUCAO_SISTEMA = """
Você auxilia um analista de segurança a explicar dados do AlienVault OTX para um cliente.
Escreva em português do Brasil, em um único parágrafo curto, claro e profissional.
Use somente os dados recebidos. Não invente risco, origem, intenção ou conclusão.
Nunca afirme que um indicador é seguro. Se não houver evidências, diga apenas que o OTX
não retornou evidências nesta consulta e que isso não garante segurança.
""".strip()
