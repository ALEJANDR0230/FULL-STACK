import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Paciente(Base):
    __tablename__ = "pacientes"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), unique=True)
    fecha_nacimiento: Mapped[str | None] = mapped_column(String(10))
    sexo: Mapped[str | None] = mapped_column(String(20))
    cedula: Mapped[str | None] = mapped_column(String(20))

    # Relaciones bidireccionales completas
    user: Mapped["User"] = relationship(
        back_populates="paciente",
        lazy="joined",
    )
    estudios: Mapped[list["Estudio"]] = relationship(
        back_populates="paciente", cascade="all, delete-orphan"
    )
