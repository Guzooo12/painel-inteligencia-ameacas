from datetime import UTC, datetime

import pytest
import httpx
from pydantic import SecretStr

from app.core.config import Settings
from app.core.erros import IANaoConfigurada
from app.integracoes.gemini import ClienteGemini
from app.schemas.consulta import ConsultaResultado, EstadoConsulta, TipoIndicador
from app.services.briefing import ServicoBriefing


class ClienteGeminiFalso:
    modelo = "modelo-de-teste"

    def __init__(self):
        self.instrucao_recebida = ""

    def gerar_texto(self, instrucao):
        self.instrucao_recebida = instrucao
        return "O OTX retornou duas evidências relacionadas ao indicador consultado."


def test_gera_briefing_com_dados_normalizados():
    cliente = ClienteGeminiFalso()
    consulta = ConsultaResultado(
        id=12,
        indicador="exemplo.com",
        tipo=TipoIndicador.DOMINIO,
        estado=EstadoConsulta.EVIDENCIAS_ENCONTRADAS,
        quantidade_evidencias=2,
        consultado_em=datetime.now(UTC),
    )

    resultado = ServicoBriefing(cliente).gerar(consulta)

    assert resultado.consulta_id == 12
    assert resultado.modelo == "modelo-de-teste"
    assert "exemplo.com" in cliente.instrucao_recebida
    assert '"quantidade_evidencias": 2' in cliente.instrucao_recebida


def test_rejeita_briefing_sem_chave_configurada():
    configuracoes = Settings(
        otx_api_key=SecretStr("chave-otx-de-teste"),
        gemini_api_key=None,
    )

    with pytest.raises(IANaoConfigurada):
        ClienteGemini(configuracoes)


def test_usa_modelo_alternativo_quando_principal_esta_sobrecarregado():
    modelos_chamados = []

    def responder(requisicao):
        modelos_chamados.append(requisicao.url.path)
        if "gemini-principal" in requisicao.url.path:
            return httpx.Response(503, json={"error": {"status": "UNAVAILABLE"}})
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {"content": {"parts": [{"text": "Briefing gerado."}]}}
                ]
            },
        )

    configuracoes = Settings(
        otx_api_key=SecretStr("chave-otx-de-teste"),
        gemini_api_key=SecretStr("chave-gemini-de-teste"),
        gemini_modelo="gemini-principal",
        gemini_modelo_alternativo="gemini-alternativo",
    )
    cliente = ClienteGemini(configuracoes, httpx.MockTransport(responder))

    assert cliente.gerar_texto("Dados da consulta") == "Briefing gerado."
    assert cliente.modelo == "gemini-alternativo"
    assert len(modelos_chamados) == 2


def test_usa_modelo_alternativo_quando_resposta_fica_incompleta():
    def responder(requisicao):
        if "gemini-principal" in requisicao.url.path:
            return httpx.Response(
                200,
                json={
                    "candidates": [
                        {
                            "content": {"parts": [{"text": "Texto pela metade"}]},
                            "finishReason": "MAX_TOKENS",
                        }
                    ]
                },
            )
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {"parts": [{"text": "Briefing completo."}]},
                        "finishReason": "STOP",
                    }
                ]
            },
        )

    configuracoes = Settings(
        otx_api_key=SecretStr("chave-otx-de-teste"),
        gemini_api_key=SecretStr("chave-gemini-de-teste"),
        gemini_modelo="gemini-principal",
        gemini_modelo_alternativo="gemini-alternativo",
    )
    cliente = ClienteGemini(configuracoes, httpx.MockTransport(responder))

    assert cliente.gerar_texto("Dados da consulta") == "Briefing completo."
    assert cliente.modelo == "gemini-alternativo"
