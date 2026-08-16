from app.schemas.consulta import EstadoConsulta, TipoIndicador
from app.services.normalizacao import normalizar_resposta_otx
from app.services.validacao import IndicadorValidado


def test_normaliza_resposta_e_limita_cinco_pulses():
    indicador = IndicadorValidado("exemplo.com", TipoIndicador.DOMINIO, "domain")
    dados = {
        "pulse_info": {
            "count": 8,
            "pulses": [
                {"name": f"Pulse {numero}", "tags": ["teste"]}
                for numero in range(8)
            ],
        },
        "false_positive": False,
    }
    resultado = normalizar_resposta_otx(indicador, dados)
    assert resultado.estado == EstadoConsulta.EVIDENCIAS_ENCONTRADAS
    assert resultado.quantidade_evidencias == 8
    assert len(resultado.pulses) == 5


def test_zero_pulses_nao_e_classificado_como_seguro():
    indicador = IndicadorValidado("google.com", TipoIndicador.DOMINIO, "domain")
    dados = {"pulse_info": {"count": 0, "pulses": []}}
    resultado = normalizar_resposta_otx(indicador, dados)
    assert resultado.estado == EstadoConsulta.SEM_EVIDENCIAS

