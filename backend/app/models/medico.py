import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Medico(Base):
    __tablename__ = "medicos"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), unique=True)
    cedula_profesional: Mapped[str | None] = mapped_column(String(30), unique=True)
    especialidad: Mapped[str | None] = mapped_column(String(100))

    # Relaciones bidireccionales completas
    user: Mapped["User"] = relationship(
        back_populates="medico",
        lazy="joined",  # carga el user junto con el medico automáticamente
    )
