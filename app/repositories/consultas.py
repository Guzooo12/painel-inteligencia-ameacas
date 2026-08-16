import json
from datetime import UTC, datetime

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.erros import ConsultaNaoEncontrada
from app.models.consulta import Consulta
from app.schemas.consulta import (
    ConsultaResultado,
    EstadoConsulta,
    PulseResumo,
    TipoIndicador,
)


class RepositorioConsultas:
    def __init__(self, sessao: Session) -> None:
        self.sessao = sessao

    def salvar(self, resultado: ConsultaResultado) -> ConsultaResultado:
        registro = Consulta(
            indicador=resultado.indicador,
            tipo=resultado.tipo.value,
            fonte=resultado.fonte,
            estado=resultado.estado.value,
            quantidade_evidencias=resultado.quantidade_evidencias,
            pulses_json=json.dumps(
                [pulse.model_dump(mode="json") for pulse in resultado.pulses],
                ensure_ascii=False,
            ),
            detalhes_json=json.dumps(resultado.detalhes, ensure_ascii=False),
            erro=resultado.erro,
            consultado_em=resultado.consultado_em,
        )
        self.sessao.add(registro)
        self.sessao.commit()
        self.sessao.refresh(registro)
        return self._para_resultado(registro)

    def listar(self, limite: int = 50) -> list[ConsultaResultado]:
        consulta = select(Consulta).order_by(desc(Consulta.consultado_em)).limit(limite)
        registros = self.sessao.scalars(consulta).all()
        return [self._para_resultado(registro) for registro in registros]

    def obter(self, consulta_id: int) -> ConsultaResultado:
        registro = self.sessao.get(Consulta, consulta_id)
        if registro is None:
            raise ConsultaNaoEncontrada()
        return self._para_resultado(registro)

    @staticmethod
    def _para_resultado(registro: Consulta) -> ConsultaResultado:
        consultado_em = registro.consultado_em
        if consultado_em.tzinfo is None:
            consultado_em = consultado_em.replace(tzinfo=UTC)

        return ConsultaResultado(
            id=registro.id,
            indicador=registro.indicador,
            tipo=TipoIndicador(registro.tipo),
            fonte=registro.fonte,
            estado=EstadoConsulta(registro.estado),
            quantidade_evidencias=registro.quantidade_evidencias,
            pulses=[PulseResumo.model_validate(item) for item in json.loads(registro.pulses_json)],
            detalhes=json.loads(registro.detalhes_json),
            consultado_em=consultado_em,
            erro=registro.erro,
        )

