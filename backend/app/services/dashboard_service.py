from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, desc
from datetime import datetime, timezone

from app.schemas.dashboard import (
    DashboardStats, ActividadReciente, AlertaClinica,
    MedicoActivo, EstudioReciente,
)
from app.models.user          import User
from app.models.medico        import Medico
from app.models.paciente      import Paciente
from app.models.estudio       import Estudio
from app.models.opinion       import Opinion
from app.models.refresh_token import RefreshToken
from app.models.resultado     import Resultado


# ── 1. Estadísticas generales ────────────────────────────────────────────────

async def get_dashboard_stats(db: AsyncSession) -> DashboardStats:
    total_pacientes  = (await db.execute(select(func.count(Paciente.id)))).scalar() or 0
    total_medicos    = (await db.execute(select(func.count(Medico.id)))).scalar()   or 0
    total_estudios   = (await db.execute(select(func.count(Estudio.id)))).scalar()  or 0
    total_opiniones  = (await db.execute(select(func.count(Opinion.id)))).scalar()  or 0
    sesiones_activas = (await db.execute(
        select(func.count(RefreshToken.id))
        .where(
            RefreshToken.expires_at > datetime.now(timezone.utc),
            RefreshToken.revoked == False,
        )
    )).scalar() or 0

    return DashboardStats(
        total_pacientes=total_pacientes,
        total_medicos=total_medicos,
        total_estudios=total_estudios,
        total_opiniones=total_opiniones,
        sesiones_activas=sesiones_activas,
    )


# ── 2. Actividad reciente ────────────────────────────────────────────────────

async def get_recent_activity(db: AsyncSession, limit: int = 20) -> list[ActividadReciente]:
    estudios_rows = (await db.execute(
        select(Estudio, User.nombre.label("paciente_nombre"))
        .join(Paciente, Estudio.paciente_id == Paciente.id)
        .join(User,     Paciente.user_id    == User.id)
        .order_by(desc(Estudio.created_at))
        .limit(limit)
    )).all()

    opiniones_rows = (await db.execute(
        select(Opinion, User.nombre.label("medico_nombre"))
        .join(User, Opinion.medico_id == User.id)
        .order_by(desc(Opinion.fecha))
        .limit(limit)
    )).all()

    actividad: list[ActividadReciente] = []

    for estudio, paciente_nombre in estudios_rows:
        actividad.append(ActividadReciente(
            tipo="estudio",
            descripcion=f"{estudio.tipo_estudio or 'Estudio'} — {paciente_nombre}",
            fecha=estudio.created_at,
        ))

    for opinion, medico_nombre in opiniones_rows:
        actividad.append(ActividadReciente(
            tipo="opinion",
            descripcion=f"Opinión emitida por Dr. {medico_nombre}",
            fecha=opinion.fecha,
        ))

    actividad.sort(key=lambda x: x.fecha, reverse=True)
    return actividad[:limit]


# ── 3. Ranking de médicos activos ────────────────────────────────────────────

async def get_medicos_activos(db: AsyncSession, limit: int = 10) -> list[MedicoActivo]:
    rows = (await db.execute(
        select(
            User.nombre.label("medico"),
            func.count(Opinion.id).label("cantidad_opiniones"),
        )
        .join(Opinion, Opinion.medico_id == User.id)
        .group_by(User.id, User.nombre)
        .order_by(desc("cantidad_opiniones"))
        .limit(limit)
    )).all()

    return [
        MedicoActivo(medico=row.medico, cantidad_opiniones=row.cantidad_opiniones)
        for row in rows
    ]


# ── 4. Alertas clínicas ──────────────────────────────────────────────────────

async def get_alertas_clinicas(db: AsyncSession, limit: int = 50) -> list[AlertaClinica]:
    rows = (await db.execute(
        select(
            User.nombre.label("paciente"),
            Resultado.analito,
            Resultado.valor_numerico,
            Resultado.ref_high,
        )
        .join(Estudio,  Resultado.estudio_id  == Estudio.id)
        .join(Paciente, Estudio.paciente_id   == Paciente.id)
        .join(User,     Paciente.user_id      == User.id)
        .where(
            Resultado.valor_numerico != None,
            Resultado.ref_high       != None,
            Resultado.valor_numerico >  Resultado.ref_high,
        )
        .order_by(desc(Resultado.valor_numerico))
        .limit(limit)
    )).all()

    alertas = []
    for row in rows:
        factor  = row.valor_numerico / row.ref_high if row.ref_high else 1
        estatus = "CRITICO" if factor >= 2 else "ALTO"
        alertas.append(AlertaClinica(
            paciente=row.paciente,
            analito=row.analito,
            valor=row.valor_numerico,
            estatus=estatus,
        ))
    return alertas


# ── 5. Estudios recientes ────────────────────────────────────────────────────

async def get_estudios_recientes(db: AsyncSession, limit: int = 20) -> list[EstudioReciente]:
    rows = (await db.execute(
        select(
            User.nombre.label("paciente"),
            Estudio.laboratorio,
            Estudio.created_at.label("fecha"),
            Estudio.tipo_estudio,
        )
        .join(Paciente, Estudio.paciente_id == Paciente.id)
        .join(User,     Paciente.user_id    == User.id)
        .order_by(desc(Estudio.created_at))
        .limit(limit)
    )).all()

    return [
        EstudioReciente(
            paciente=row.paciente,
            laboratorio=row.laboratorio or "—",
            fecha=row.fecha,
            tipo_estudio=row.tipo_estudio or "—",
        )
        for row in rows
    ]