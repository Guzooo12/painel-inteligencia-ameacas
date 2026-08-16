import ipaddress
import re
from dataclasses import dataclass

from app.core.erros import IndicadorInvalido
from app.schemas.consulta import ConsultaEntrada, TipoIndicador


PADRAO_DOMINIO = re.compile(
    r"^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+"
    r"[a-zA-Z]{2,63}$"
)
TAMANHOS_HASH = {32: "md5", 40: "sha1", 64: "sha256"}


@dataclass(frozen=True)
class IndicadorValidado:
    valor: str
    tipo: TipoIndicador
    tipo_otx: str


def validar_indicador(entrada: ConsultaEntrada) -> IndicadorValidado:
    if entrada.tipo == TipoIndicador.IP:
        return _validar_ip(entrada.valor)
    if entrada.tipo == TipoIndicador.DOMINIO:
        return _validar_dominio(entrada.valor)
    return _validar_hash(entrada.valor)


def _validar_ip(valor: str) -> IndicadorValidado:
    try:
        endereco = ipaddress.ip_address(valor)
    except ValueError as erro:
        raise IndicadorInvalido("Informe um endereço IPv4 ou IPv6 válido.") from erro

    tipo_otx = "IPv4" if endereco.version == 4 else "IPv6"
    return IndicadorValidado(str(endereco), TipoIndicador.IP, tipo_otx)


def _validar_dominio(valor: str) -> IndicadorValidado:
    dominio = valor.lower().rstrip(".")
    if not PADRAO_DOMINIO.fullmatch(dominio):
        raise IndicadorInvalido("Informe um domínio válido, como exemplo.com.")
    return IndicadorValidado(dominio, TipoIndicador.DOMINIO, "domain")


def _validar_hash(valor: str) -> IndicadorValidado:
    hash_normalizado = valor.lower()
    algoritmo = TAMANHOS_HASH.get(len(hash_normalizado))
    if not algoritmo or not re.fullmatch(r"[0-9a-f]+", hash_normalizado):
        raise IndicadorInvalido("Informe um hash MD5, SHA-1 ou SHA-256 válido.")
    return IndicadorValidado(hash_normalizado, TipoIndicador.HASH, "file")

