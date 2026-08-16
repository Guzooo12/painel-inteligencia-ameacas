class ErroAplicacao(Exception):
    """Erro conhecido que pode ser apresentado de forma segura ao usuário."""

    codigo_http = 500
    mensagem = "Ocorreu um erro interno na aplicação."

    def __init__(self, mensagem: str | None = None) -> None:
        super().__init__(mensagem or self.mensagem)
        self.mensagem = mensagem or self.mensagem


class IndicadorInvalido(ErroAplicacao):
    codigo_http = 422
    mensagem = "O indicador informado não corresponde ao tipo selecionado."


class AutenticacaoOTXInvalida(ErroAplicacao):
    codigo_http = 502
    mensagem = "Não foi possível autenticar na fonte de inteligência."


class LimiteOTXAtingido(ErroAplicacao):
    codigo_http = 503
    mensagem = "O limite de consultas da fonte de inteligência foi atingido."


class OTXIndisponivel(ErroAplicacao):
    codigo_http = 503
    mensagem = "A fonte de inteligência está indisponível no momento."


class TempoLimiteOTX(ErroAplicacao):
    codigo_http = 504
    mensagem = "A fonte de inteligência demorou mais que o esperado para responder."


class RespostaOTXInvalida(ErroAplicacao):
    codigo_http = 502
    mensagem = "A fonte de inteligência retornou uma resposta inesperada."


class ConsultaNaoEncontrada(ErroAplicacao):
    codigo_http = 404
    mensagem = "A consulta solicitada não foi encontrada."


class IANaoConfigurada(ErroAplicacao):
    codigo_http = 503
    mensagem = "O resumo por IA não está configurado nesta instalação."


class IAIndisponivel(ErroAplicacao):
    codigo_http = 503
    mensagem = "O serviço de resumo por IA está indisponível no momento."


class RespostaIAInvalida(ErroAplicacao):
    codigo_http = 502
    mensagem = "O serviço de resumo por IA retornou uma resposta inesperada."


class LimiteBriefingAtingido(ErroAplicacao):
    codigo_http = 429
    mensagem = (
        "Recebemos várias solicitações em pouco tempo. "
        "Aguarde alguns segundos e tente gerar o briefing novamente."
    )
