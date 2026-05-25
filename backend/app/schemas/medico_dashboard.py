# app/schemas/medico_dashboard.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ResultadoSchema(BaseModel):
    id: str
    analito: str
    valor_numerico: Optional[float]
    unidad: Optional[str]
    estatus: str
    ref_low: Optional[float]
    ref_high: Optional[float]

    class Config:
        from_attributes = True


class EstudioPendienteSchema(BaseModel):
    id: str
    paciente_id: str
    paciente_nombre: str
    fecha: str
    laboratorio: Optional[str]
    tipo_estudio: Optional[str]
    resultados: List[ResultadoSchema]

    class Config:
        from_attributes = True


class EstudioConOpinionSchema(BaseModel):
    id: str
    paciente_id: str
    paciente_nombre: str
    fecha: str
    laboratorio: Optional[str]
    tipo_estudio: Optional[str]
    opinion: str
    opinion_fecha: str
    resultados: List[ResultadoSchema]

    class Config:
        from_attributes = True


class AlertaCriticaSchema(BaseModel):
    estudio_id: str
    paciente_id: str
    paciente_nombre: str
    analito: str
    valor_numerico: Optional[float]
    unidad: Optional[str]
    estatus: str
    ref_low: Optional[float]
    ref_high: Optional[float]
    fecha_estudio: str

    class Config:
        from_attributes = True


class MedicoStatsSchema(BaseModel):
    total_pendientes: int
    total_opiniones: int
    total_criticos: int
    total_pacientes: int


class OpinionPayload(BaseModel):
    opinion: str


class OpinionResponse(BaseModel):
    id: str
    estudio_id: str
    medico_id: str
    opinion: str
    fecha: str

    class Config:
        from_attributes = True