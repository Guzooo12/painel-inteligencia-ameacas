from collections import defaultdict, deque
from collections.abc import Callable
from math import ceil
from threading import Lock
from time import monotonic

from app.core.erros import LimiteBriefingAtingido


class LimitadorBriefing:
    """Limita chamadas ao briefing dentro do processo atual da aplicação."""

    def __init__(
        self,
        limite_por_minuto: int,
        intervalo_consulta_segundos: int,
        relogio: Callable[[], float] = monotonic,
    ) -> None:
        self.limite_por_minuto = limite_por_minuto
        self.intervalo_consulta_segundos = intervalo_consulta_segundos
        self.relogio = relogio
        self._tentativas_por_ip: dict[str, deque[float]] = defaultdict(deque)
        self._ultima_tentativa_consulta: dict[tuple[str, int], float] = {}
        self._trava = Lock()

    def verificar(self, endereco_ip: str, consulta_id: int) -> None:
        agora = self.relogio()

        with self._trava:
            tentativas = self._tentativas_por_ip[endereco_ip]
            while tentativas and agora - tentativas[0] >= 60:
                tentativas.popleft()

            chave_consulta = (endereco_ip, consulta_id)
            consultas_expiradas = [
                chave
                for chave, horario in self._ultima_tentativa_consulta.items()
                if agora - horario >= self.intervalo_consulta_segundos
            ]
            for chave in consultas_expiradas:
                del self._ultima_tentativa_consulta[chave]

            ultima_tentativa = self._ultima_tentativa_consulta.get(chave_consulta)
            if ultima_tentativa is not None:
                tempo_passado = agora - ultima_tentativa
                if tempo_passado < self.intervalo_consulta_segundos:
                    restante = ceil(self.intervalo_consulta_segundos - tempo_passado)
                    raise LimiteBriefingAtingido(
                        "Este briefing acabou de ser solicitado. "
                        f"Aguarde cerca de {restante} segundos e tente novamente."
                    )

            if len(tentativas) >= self.limite_por_minuto:
                restante = ceil(60 - (agora - tentativas[0]))
                raise LimiteBriefingAtingido(
                    "Recebemos várias solicitações em pouco tempo. "
                    f"Aguarde cerca de {restante} segundos e tente novamente."
                )

            tentativas.append(agora)
            self._ultima_tentativa_consulta[chave_consulta] = agora
