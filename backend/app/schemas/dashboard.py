from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DashboardStats(BaseModel):
    total_pacientes: int
    total_medicos: int
    total_estudios: int
    total_opiniones: int
    sesiones_activas: int

    class Config:
        from_attributes = True


class ActividadReciente(BaseModel):
    tipo: str          # "estudio" | "opinion"
    descripcion: str
    fecha: datetime

    class Config:
        from_attributes = True


class AlertaClinica(BaseModel):
    paciente: str
    analito: str
    valor: float
    estatus: str       # "ALTO" | "CRITICO"

    class Config:
        from_attributes = True


class MedicoActivo(BaseModel):
    medico: str
    cantidad_opiniones: int

    class Config:
        from_attributes = True


class EstudioReciente(BaseModel):
    paciente: str
    laboratorio: str
    fecha: datetime
    tipo_estudio: str

    class Config:
        from_attributes = True
