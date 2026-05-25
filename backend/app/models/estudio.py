import uuid
from sqlalchemy import String, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Estudio(Base):
    __tablename__ = "estudios"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    paciente_id: Mapped[str] = mapped_column(ForeignKey("pacientes.id"))
    fecha: Mapped[str] = mapped_column(String(10), nullable=False)
    laboratorio: Mapped[str | None] = mapped_column(String(150))
    tipo_estudio: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relaciones
    paciente: Mapped["Paciente"] = relationship(back_populates="estudios")
    resultados: Mapped[list["Resultado"]] = relationship(
        back_populates="estudio",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    # Cambiado a lista: un estudio puede tener varias opiniones
    opiniones: Mapped[list["Opinion"]] = relationship(
        back_populates="estudio",
        cascade="all, delete-orphan",
    )