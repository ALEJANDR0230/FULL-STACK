from pydantic import BaseModel, EmailStr
from typing import Optional


class MedicoCreate(BaseModel):
    nombre: str
    correo: EmailStr
    password: str
    telefono: Optional[str] = None
    cedula_profesional: Optional[str] = None
    especialidad: Optional[str] = None


class MedicoUpdate(BaseModel):
    correo:   Optional[EmailStr] = None
    password: Optional[str]      = None
    telefono: Optional[str]      = None


class MedicoOut(BaseModel):
    id: str
    nombre: str
    correo: str
    telefono: Optional[str]
    rol: str
    activo: bool
    cedula_profesional: Optional[str] = None
    especialidad: Optional[str]       = None

    model_config = {"from_attributes": True}