from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class OpinionCreate(BaseModel):
    estudio_id: str
    opinion: str
    dieta: Optional[str] = None       # clave de dieta recomendada


class OpinionUpdate(BaseModel):
    opinion: str
    dieta: Optional[str] = None       # permite actualizar también la dieta


class OpinionOut(BaseModel):
    id: str
    estudio_id: str
    medico_id: str
    opinion: str
    dieta: Optional[str] = None
    fecha: Optional[datetime] = None
    # Campos enriquecidos que devuelve /mis-opiniones
    paciente_nombre: Optional[str] = None
    tipo_estudio: Optional[str] = None
    fecha_estudio: Optional[str] = None

    model_config = {"from_attributes": True}