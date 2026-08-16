from typing import Annotated 

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.core.config import Settings, get_settings
from app.integracoes.otx import ClienteOTX
from app.integracoes.gemini import ClienteGemini
from app.repositories.consultas import RepositorioConsultas
from app.schemas.consulta import BriefingResultado, ConsultaEntrada, ConsultaResultado
from app.services.briefing import ServicoBriefing
from app.services.consulta import ServicoConsulta
from app.services.limite_briefing import LimitadorBriefing


rotas = APIRouter(prefix="/api/consultas", tags=["Consultas"]) #Faz as rotas da API de consultas serem agrupadas sob o prefixo "/api/consultas" e categorizadas com a tag "Consultas" para documentação e organização.
configuracoes_iniciais = get_settings() #puxa as configurações iniciais do arquivo config no core para iniciar as configurações
limitador_briefing = LimitadorBriefing( #limata o uso de briefing
    limite_por_minuto=configuracoes_iniciais.briefing_limite_por_minuto,
    intervalo_consulta_segundos=configuracoes_iniciais.briefing_intervalo_segundos,
)


def obter_servico_consulta( #função para obter serviço de consulta
    sessao: Annotated[Session, Depends(obter_sessao)], #annotated é usado como anotação, usado para fornecer informações adicionais sobre o tipo de dado, nesse caso, a sessão do banco de dados é obtida através da dependência "obter_sessao"
    configuracoes: Annotated[Settings, Depends(get_settings)],
) -> ServicoConsulta:
    return ServicoConsulta(
        cliente_otx=ClienteOTX(configuracoes),
        repositorio=RepositorioConsultas(sessao),
    )


@rotas.post("", response_model=ConsultaResultado, status_code=status.HTTP_201_CREATED) #post para criar uma consulta, vai ser usado para solicitar na api algum dominio, ip ou hash e vai retornar o resultado da consulta
def consultar_indicador(
    entrada: ConsultaEntrada,
    servico: Annotated[ServicoConsulta, Depends(obter_servico_consulta)],
) -> ConsultaResultado:
    return servico.consultar(entrada)


@rotas.get("", response_model=list[ConsultaResultado]) #get para listar as consultas feitas, vai retornar uma lista de resultados de consultas
def listar_consultas(
    sessao: Annotated[Session, Depends(obter_sessao)],
    limite: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[ConsultaResultado]:
    return RepositorioConsultas(sessao).listar(limite)


@rotas.get("/{consulta_id}", response_model=ConsultaResultado) #get para obter uma consulta específica pelo seu ID, vai retornar o resultado da consulta correspondente ao ID fornecido
def obter_consulta(
    consulta_id: int,
    sessao: Annotated[Session, Depends(obter_sessao)],
) -> ConsultaResultado:
    return RepositorioConsultas(sessao).obter(consulta_id)


@rotas.post("/{consulta_id}/briefing", response_model=BriefingResultado) #post para gerar um briefing de uma consulta específica pelo seu ID, vai retornar o resultado do briefing correspondente ao ID fornecido
def gerar_briefing(
    consulta_id: int,
    request: Request,
    sessao: Annotated[Session, Depends(obter_sessao)],
    configuracoes: Annotated[Settings, Depends(get_settings)],
) -> BriefingResultado:
    consulta = RepositorioConsultas(sessao).obter(consulta_id)
    endereco_ip = request.client.host if request.client else "desconhecido"
    limitador_briefing.verificar(endereco_ip, consulta_id)
    servico = ServicoBriefing(ClienteGemini(configuracoes))
    return servico.gerar(consulta)
