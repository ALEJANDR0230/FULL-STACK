from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services import dashboard_service, audit_service
from app.schemas.dashboard import (
    DashboardStats, ActividadReciente, AlertaClinica,
    MedicoActivo, EstudioReciente,
)

router = APIRouter(
    prefix="/admin/dashboard",
    tags=["Admin — Dashboard"],
)


@router.get("/stats", response_model=DashboardStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    return await dashboard_service.get_dashboard_stats(db)


@router.get("/activity", response_model=list[ActividadReciente])
async def get_activity(limit: int = 20, db: AsyncSession = Depends(get_db)):
    return await dashboard_service.get_recent_activity(db, limit=limit)


@router.get("/medicos", response_model=list[MedicoActivo])
async def get_medicos(limit: int = 10, db: AsyncSession = Depends(get_db)):
    return await dashboard_service.get_medicos_activos(db, limit=limit)


@router.get("/alertas", response_model=list[AlertaClinica])
async def get_alertas(db: AsyncSession = Depends(get_db)):
    return await dashboard_service.get_alertas_clinicas(db)


@router.get("/estudios", response_model=list[EstudioReciente])
async def get_estudios(limit: int = 20, db: AsyncSession = Depends(get_db)):
    return await dashboard_service.get_estudios_recientes(db, limit=limit)


@router.get("/sessions")
async def get_sessions(db: AsyncSession = Depends(get_db)):
    return await audit_service.get_active_sessions(db)


@router.get("/logins")
async def get_logins(limit: int = 50, db: AsyncSession = Depends(get_db)):
    return await audit_service.get_recent_logins(db, limit=limit)