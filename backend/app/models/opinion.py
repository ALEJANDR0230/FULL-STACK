import uuid
from sqlalchemy import String, ForeignKey, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Opinion(Base):
    __tablename__ = "opiniones"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    # Sin unique=True → permite múltiples opiniones por estudio
    estudio_id: Mapped[str] = mapped_column(ForeignKey("estudios.id"))
    medico_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    opinion: Mapped[str] = mapped_column(Text, nullable=False)
    dieta: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fecha: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relaciones
    estudio: Mapped["Estudio"] = relationship(back_populates="opiniones")
    medico: Mapped["User"] = relationship(
        back_populates="opiniones", foreign_keys=[medico_id]
    )