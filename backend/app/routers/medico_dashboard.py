# app/routers/medico_dashboard.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.dependencies import require_role
from app.models.user import User
from app.schemas.medico_dashboard import (
    MedicoStatsSchema, EstudioPendienteSchema,
    EstudioConOpinionSchema, AlertaCriticaSchema,
    OpinionPayload, OpinionResponse,
)
from app.services import medico_dashboard_service as svc

router = APIRouter(prefix="/medico", tags=["Médico Dashboard"])

MedicoActivo = Depends(require_role("medico"))


@router.get("/stats", response_model=MedicoStatsSchema)
async def stats(db: AsyncSession = Depends(get_db), medico: User = MedicoActivo):
    return await svc.get_medico_stats(db, medico_id=medico.id)


@router.get("/pendientes", response_model=List[EstudioPendienteSchema])
async def pendientes(limit: int = 50, db: AsyncSession = Depends(get_db), medico: User = MedicoActivo):
    return await svc.get_estudios_pendientes(db, medico_id=medico.id, limit=limit)


@router.get("/historial", response_model=List[EstudioConOpinionSchema])
async def historial(limit: int = 50, db: AsyncSession = Depends(get_db), medico: User = MedicoActivo):
    return await svc.get_historial_opiniones(db, medico_id=medico.id, limit=limit)


@router.get("/alertas", response_model=List[AlertaCriticaSchema])
async def alertas(db: AsyncSession = Depends(get_db), medico: User = MedicoActivo):
    return await svc.get_alertas_criticas(db)


@router.post("/opinion/{estudio_id}", response_model=OpinionResponse, status_code=201)
async def guardar_opinion(
    estudio_id: str,
    payload: OpinionPayload,
    db: AsyncSession = Depends(get_db),
    medico: User = MedicoActivo,
):
    if not payload.opinion.strip():
        raise HTTPException(status_code=422, detail="La opinión no puede estar vacía.")
    opinion = await svc.guardar_opinion(
        db, estudio_id=estudio_id, medico_id=medico.id, texto=payload.opinion.strip()
    )
    return OpinionResponse(
        id=opinion.id,
        estudio_id=opinion.estudio_id,
        medico_id=opinion.medico_id,
        opinion=opinion.opinion,
        fecha=opinion.fecha.isoformat(),
    )