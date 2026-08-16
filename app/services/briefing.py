import json

from app.core.erros import ConsultaNaoEncontrada
from app.integracoes.gemini import ClienteGemini
from app.schemas.consulta import BriefingResultado, ConsultaResultado


class ServicoBriefing:
    def __init__(self, cliente_gemini: ClienteGemini) -> None:
        self.cliente_gemini = cliente_gemini

    def gerar(self, consulta: ConsultaResultado) -> BriefingResultado:
        if consulta.id is None:
            raise ConsultaNaoEncontrada()

        dados_objetivos = {
            "indicador": consulta.indicador,
            "tipo": consulta.tipo.value,
            "fonte": consulta.fonte,
            "estado": consulta.estado.value,
            "quantidade_evidencias": consulta.quantidade_evidencias,
            "detalhes": consulta.detalhes,
            "pulses": [
                {
                    "nome": pulse.nome,
                    "descricao": pulse.descricao,
                    "tags": pulse.tags,
                    "adversario": pulse.adversario,
                    "familias_malware": pulse.familias_malware,
                }
                for pulse in consulta.pulses
            ],
        }
        instrucao = (
            "Gere um briefing para o cliente com base nestes dados objetivos:\n"
            + json.dumps(dados_objetivos, ensure_ascii=False)
        )
        texto = self.cliente_gemini.gerar_texto(instrucao)
        return BriefingResultado(
            consulta_id=consulta.id,
            briefing=texto,
            modelo=self.cliente_gemini.modelo,
        )
