import pytest

from app.core.erros import IndicadorInvalido, OTXIndisponivel
from app.schemas.consulta import ConsultaEntrada, EstadoConsulta, TipoIndicador
from app.services.consulta import ServicoConsulta


class ClienteOTXComFalha:
    def consultar(self, tipo_otx, indicador):
        raise OTXIndisponivel()


class RepositorioEmMemoria:
    def __init__(self):
        self.resultados = []

    def salvar(self, resultado):
        self.resultados.append(resultado)
        return resultado


def test_registra_falha_externa_de_indicador_valido():
    repositorio = RepositorioEmMemoria()
    servico = ServicoConsulta(ClienteOTXComFalha(), repositorio)
    entrada = ConsultaEntrada(tipo=TipoIndicador.DOMINIO, valor="exemplo.com")

    with pytest.raises(OTXIndisponivel):
        servico.consultar(entrada)

    assert len(repositorio.resultados) == 1
    assert repositorio.resultados[0].estado == EstadoConsulta.INDISPONIVEL


def test_nao_registra_entrada_invalida():
    repositorio = RepositorioEmMemoria()
    servico = ServicoConsulta(ClienteOTXComFalha(), repositorio)
    entrada = ConsultaEntrada(tipo=TipoIndicador.IP, valor="ip-invalido")

    with pytest.raises(IndicadorInvalido):
        servico.consultar(entrada)

    assert repositorio.resultados == []

