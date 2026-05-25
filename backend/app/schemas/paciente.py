from pydantic import BaseModel
from typing import Optional


class PacienteUpdate(BaseModel):
    fecha_nacimiento: Optional[str] = None
    sexo: Optional[str] = None
    cedula: Optional[str] = None


class PacienteOut(BaseModel):
    id: str
    nombre: str
    correo: str
    telefono: Optional[str]
    fecha_nacimiento: Optional[str] = None
    sexo: Optional[str] = None

    model_config = {"from_attributes": True}
