import pytest

from app.core.erros import LimiteBriefingAtingido
from app.services.limite_briefing import LimitadorBriefing


class RelogioFalso:
    def __init__(self):
        self.agora = 1000.0

    def __call__(self):
        return self.agora

    def avancar(self, segundos):
        self.agora += segundos


def test_impede_nova_geracao_imediata_da_mesma_consulta():
    relogio = RelogioFalso()
    limitador = LimitadorBriefing(5, 30, relogio)
    limitador.verificar("127.0.0.1", 10)

    with pytest.raises(LimiteBriefingAtingido, match="Aguarde cerca de 30 segundos"):
        limitador.verificar("127.0.0.1", 10)


def test_libera_consulta_depois_do_intervalo():
    relogio = RelogioFalso()
    limitador = LimitadorBriefing(5, 30, relogio)
    limitador.verificar("127.0.0.1", 10)
    relogio.avancar(30)

    limitador.verificar("127.0.0.1", 10)


def test_limita_quantidade_de_consultas_diferentes_por_ip():
    relogio = RelogioFalso()
    limitador = LimitadorBriefing(2, 30, relogio)
    limitador.verificar("127.0.0.1", 1)
    limitador.verificar("127.0.0.1", 2)

    with pytest.raises(LimiteBriefingAtingido, match="várias solicitações"):
        limitador.verificar("127.0.0.1", 3)


def test_separa_limite_por_endereco_ip():
    relogio = RelogioFalso()
    limitador = LimitadorBriefing(1, 30, relogio)
    limitador.verificar("10.0.0.1", 1)

    limitador.verificar("10.0.0.2", 1)
