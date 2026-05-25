from pydantic import BaseModel
from typing import Optional, List


class ResultadoCreate(BaseModel):
    analito: str
    valor_numerico: Optional[float] = None
    unidad: Optional[str] = None
    estatus: str = "normal"         
    ref_low: Optional[float] = None
    ref_high: Optional[float] = None


class EstudioCreate(BaseModel):

    fecha: str
    laboratorio: Optional[str] = None
    tipo_estudio: Optional[str] = None
    resultados: List[ResultadoCreate] = []


class ResultadoOut(BaseModel):
    id: str
    analito: str
    valor_numerico: Optional[float]
    unidad: Optional[str]
    estatus: str
    ref_low: Optional[float]
    ref_high: Optional[float]

    model_config = {"from_attributes": True}


class EstudioOut(BaseModel):
    id: str
    paciente_id: str
    fecha: str
    laboratorio: Optional[str]
    tipo_estudio: Optional[str]
    resultados: List[ResultadoOut] = []

    model_config = {"from_attributes": True}
