import uuid
from sqlalchemy import String, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Resultado(Base):
    __tablename__ = "resultados"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    estudio_id: Mapped[str] = mapped_column(ForeignKey("estudios.id"))
    analito: Mapped[str] = mapped_column(String(150), nullable=False)
    valor_numerico: Mapped[float | None] = mapped_column(Float)
    unidad: Mapped[str | None] = mapped_column(String(30))
    estatus: Mapped[str] = mapped_column(String(20))  # normal | alto | bajo
    ref_low: Mapped[float | None] = mapped_column(Float)
    ref_high: Mapped[float | None] = mapped_column(Float)

    # Relaciones
    estudio: Mapped["Estudio"] = relationship(back_populates="resultados")
