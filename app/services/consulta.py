from datetime import UTC, datetime

from app.core.erros import ErroAplicacao
from app.integracoes.otx import ClienteOTX
from app.repositories.consultas import RepositorioConsultas
from app.schemas.consulta import ConsultaEntrada, ConsultaResultado, EstadoConsulta
from app.services.normalizacao import normalizar_resposta_otx
from app.services.validacao import validar_indicador


class ServicoConsulta:
    def __init__(
        self,
        cliente_otx: ClienteOTX,
        repositorio: RepositorioConsultas,
    ) -> None:
        self.cliente_otx = cliente_otx
        self.repositorio = repositorio

    def consultar(self, entrada: ConsultaEntrada) -> ConsultaResultado:
        indicador = validar_indicador(entrada)

        try:
            dados_otx = self.cliente_otx.consultar(indicador.tipo_otx, indicador.valor)
            resultado = normalizar_resposta_otx(indicador, dados_otx)
            return self.repositorio.salvar(resultado)
        except ErroAplicacao as erro:
            resultado_indisponivel = ConsultaResultado(
                indicador=indicador.valor,
                tipo=indicador.tipo,
                estado=EstadoConsulta.INDISPONIVEL,
                consultado_em=datetime.now(UTC),
                erro=erro.mensagem,
            )
            self.repositorio.salvar(resultado_indisponivel)
            raise

