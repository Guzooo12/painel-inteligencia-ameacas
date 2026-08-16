import pytest

from app.core.erros import IndicadorInvalido
from app.schemas.consulta import ConsultaEntrada, TipoIndicador
from app.services.validacao import validar_indicador


@pytest.mark.parametrize(
    ("valor", "tipo_otx"),
    [("8.8.8.8", "IPv4"), ("2001:4860:4860::8888", "IPv6")],
)
def test_valida_enderecos_ip(valor, tipo_otx):
    entrada = ConsultaEntrada(tipo=TipoIndicador.IP, valor=valor)
    resultado = validar_indicador(entrada)
    assert resultado.tipo_otx == tipo_otx


def test_normaliza_dominio_para_minusculas():
    entrada = ConsultaEntrada(tipo=TipoIndicador.DOMINIO, valor="Exemplo.COM.")
    resultado = validar_indicador(entrada)
    assert resultado.valor == "exemplo.com"
    assert resultado.tipo_otx == "domain"


@pytest.mark.parametrize("tamanho", [32, 40, 64])
def test_valida_hashes_suportados(tamanho):
    valor = "a" * tamanho
    entrada = ConsultaEntrada(tipo=TipoIndicador.HASH, valor=valor)
    resultado = validar_indicador(entrada)
    assert resultado.valor == valor
    assert resultado.tipo_otx == "file"


@pytest.mark.parametrize(
    ("tipo", "valor"),
    [
        (TipoIndicador.IP, "999.10.10.10"),
        (TipoIndicador.DOMINIO, "https://exemplo.com/caminho"),
        (TipoIndicador.HASH, "isto-nao-e-um-hash"),
    ],
)
def test_rejeita_indicadores_invalidos(tipo, valor):
    entrada = ConsultaEntrada(tipo=tipo, valor=valor)
    with pytest.raises(IndicadorInvalido):
        validar_indicador(entrada)

