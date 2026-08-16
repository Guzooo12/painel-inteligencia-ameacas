from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação carregadas das variáveis de ambiente."""

    otx_api_key: SecretStr
    otx_url_base: str = "https://otx.alienvault.com"
    otx_timeout_segundos: float = 10.0
    banco_url: str = "sqlite:///./consultas.db"
    gemini_api_key: SecretStr | None = None
    gemini_url_base: str = "https://generativelanguage.googleapis.com"
    gemini_modelo: str = "gemini-3.6-flash"
    gemini_modelo_alternativo: str = "gemini-3.5-flash-lite"
    gemini_timeout_segundos: float = 20.0
    briefing_limite_por_minuto: int = 5
    briefing_intervalo_segundos: int = 30

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Carrega as configurações uma vez e as reutiliza sem expor valores secretos."""

    return Settings()
