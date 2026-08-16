from datetime import UTC, datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.banco import Base


class Consulta(Base):
    __tablename__ = "consultas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    indicador: Mapped[str] = mapped_column(String(253), index=True)
    tipo: Mapped[str] = mapped_column(String(20), index=True)
    fonte: Mapped[str] = mapped_column(String(50), default="AlienVault OTX")
    estado: Mapped[str] = mapped_column(String(40), index=True)
    quantidade_evidencias: Mapped[int] = mapped_column(Integer, default=0)
    pulses_json: Mapped[str] = mapped_column(Text, default="[]")
    detalhes_json: Mapped[str] = mapped_column(Text, default="{}")
    erro: Mapped[str | None] = mapped_column(Text, nullable=True)
    consultado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        index=True,
    )

