from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class TipoIndicador(str, Enum):
    IP = "ip"
    DOMINIO = "dominio"
    HASH = "hash"


class EstadoConsulta(str, Enum):
    EVIDENCIAS_ENCONTRADAS = "evidencias_encontradas"
    SEM_EVIDENCIAS = "sem_evidencias"
    INDISPONIVEL = "indisponivel"


class ConsultaEntrada(BaseModel):
    tipo: TipoIndicador
    valor: str = Field(min_length=1, max_length=253)

    @field_validator("valor")
    @classmethod
    def remover_espacos_externos(cls, valor: str) -> str:
        valor_limpo = valor.strip()
        if not valor_limpo:
            raise ValueError("O indicador não pode estar vazio.")
        return valor_limpo


class PulseResumo(BaseModel):
    nome: str
    descricao: str | None = None
    criado_em: datetime | None = None
    modificado_em: datetime | None = None
    tags: list[str] = Field(default_factory=list)
    referencias: list[str] = Field(default_factory=list)
    adversario: str | None = None
    familias_malware: list[str] = Field(default_factory=list)


class ConsultaResultado(BaseModel):
    id: int | None = None
    indicador: str
    tipo: TipoIndicador
    fonte: str = "AlienVault OTX"
    estado: EstadoConsulta
    quantidade_evidencias: int = 0
    pulses: list[PulseResumo] = Field(default_factory=list)
    detalhes: dict[str, Any] = Field(default_factory=dict)
    consultado_em: datetime
    erro: str | None = None


class BriefingResultado(BaseModel):
    consulta_id: int
    briefing: str
    modelo: str
