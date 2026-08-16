from datetime import UTC, datetime
from typing import Any

from app.core.erros import RespostaOTXInvalida
from app.schemas.consulta import (
    ConsultaResultado,
    EstadoConsulta,
    PulseResumo,
    TipoIndicador,
)
from app.services.validacao import IndicadorValidado


def normalizar_resposta_otx(
    indicador: IndicadorValidado,
    dados: dict[str, Any],
) -> ConsultaResultado:
    pulse_info = dados.get("pulse_info")
    if not isinstance(pulse_info, dict):
        raise RespostaOTXInvalida()

    quantidade = pulse_info.get("count", 0)
    pulses_brutos = pulse_info.get("pulses", [])
    if not isinstance(quantidade, int) or not isinstance(pulses_brutos, list):
        raise RespostaOTXInvalida()

    pulses = [_normalizar_pulse(pulse) for pulse in pulses_brutos[:5] if isinstance(pulse, dict)]
    estado = (
        EstadoConsulta.EVIDENCIAS_ENCONTRADAS
        if quantidade > 0
        else EstadoConsulta.SEM_EVIDENCIAS
    )

    return ConsultaResultado(
        indicador=indicador.valor,
        tipo=indicador.tipo,
        estado=estado,
        quantidade_evidencias=quantidade,
        pulses=pulses,
        detalhes=_selecionar_detalhes(indicador.tipo, dados),
        consultado_em=datetime.now(UTC),
    )


def _normalizar_pulse(dados: dict[str, Any]) -> PulseResumo:
    nome = dados.get("name") or "Pulse sem nome"
    return PulseResumo(
        nome=str(nome),
        descricao=_texto_opcional(dados.get("description")),
        criado_em=dados.get("created"),
        modificado_em=dados.get("modified"),
        tags=_lista_texto(dados.get("tags")),
        referencias=_lista_texto(dados.get("references")),
        adversario=_texto_opcional(dados.get("adversary")),
        familias_malware=_familias_malware(dados.get("malware_families")),
    )


def _selecionar_detalhes(tipo: TipoIndicador, dados: dict[str, Any]) -> dict[str, Any]:
    if tipo == TipoIndicador.IP:
        campos = ("country_name", "country_code", "asn", "region", "city", "reputation")
    elif tipo == TipoIndicador.DOMINIO:
        campos = ("false_positive", "validation")
    else:
        campos = ("type", "type_title", "false_positive", "validation")
    return {campo: dados[campo] for campo in campos if dados.get(campo) not in (None, "", [], {})}


def _lista_texto(valor: Any) -> list[str]:
    if not isinstance(valor, list):
        return []
    return [str(item) for item in valor if item not in (None, "")]


def _texto_opcional(valor: Any) -> str | None:
    return str(valor) if valor not in (None, "") else None


def _familias_malware(valor: Any) -> list[str]:
    if not isinstance(valor, list):
        return []

    familias = []
    for item in valor:
        if isinstance(item, dict):
            nome = item.get("display_name") or item.get("name")
        else:
            nome = item
        if nome:
            familias.append(str(nome))
    return familias
