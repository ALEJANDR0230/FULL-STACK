# app/services/medico_dashboard_service.py
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, desc

from app.models.user      import User
from app.models.paciente  import Paciente
from app.models.estudio   import Estudio
from app.models.opinion   import Opinion
from app.models.resultado import Resultado
from app.schemas.medico_dashboard import (
    MedicoStatsSchema,
    EstudioPendienteSchema,
    EstudioConOpinionSchema,
    AlertaCriticaSchema,
    ResultadoSchema,
)


async def _get_resultados(db: AsyncSession, estudio_id: str) -> list[ResultadoSchema]:
    rows = (await db.execute(
        select(Resultado).where(Resultado.estudio_id == estudio_id)
    )).scalars().all()
    return [
        ResultadoSchema(
            id=r.id, analito=r.analito, valor_numerico=r.valor_numerico,
            unidad=r.unidad, estatus=r.estatus, ref_low=r.ref_low, ref_high=r.ref_high,
        )
        for r in rows
    ]


async def get_medico_stats(db: AsyncSession, medico_id: str) -> MedicoStatsSchema:
    con_opinion = select(Opinion.estudio_id).scalar_subquery()

    total_pendientes = (await db.execute(
        select(func.count(Estudio.id)).where(Estudio.id.notin_(con_opinion))
    )).scalar() or 0

    total_opiniones = (await db.execute(
        select(func.count(Opinion.id)).where(Opinion.medico_id == medico_id)
    )).scalar() or 0

    total_criticos = (await db.execute(
        select(func.count(Resultado.id)).where(Resultado.estatus.in_(["CRITICO", "ALTO"]))
    )).scalar() or 0

    total_pacientes = (await db.execute(
        select(func.count(Paciente.id))
    )).scalar() or 0

    return MedicoStatsSchema(
        total_pendientes=total_pendientes,
        total_opiniones=total_opiniones,
        total_criticos=total_criticos,
        total_pacientes=total_pacientes,
    )


async def get_estudios_pendientes(
    db: AsyncSession, medico_id: str, limit: int = 50
) -> list[EstudioPendienteSchema]:
    con_opinion = select(Opinion.estudio_id).scalar_subquery()

    rows = (await db.execute(
        select(Estudio, User.nombre.label("paciente_nombre"))
        .join(Paciente, Estudio.paciente_id == Paciente.id)
        .join(User,     Paciente.user_id    == User.id)
        .where(Estudio.id.notin_(con_opinion))
        .order_by(desc(Estudio.created_at))
        .limit(limit)
    )).all()

    resultado = []
    for estudio, paciente_nombre in rows:
        resultado.append(EstudioPendienteSchema(
            id=estudio.id,
            paciente_id=estudio.paciente_id,
            paciente_nombre=paciente_nombre,
            fecha=estudio.fecha,
            laboratorio=estudio.laboratorio,
            tipo_estudio=estudio.tipo_estudio,
            resultados=await _get_resultados(db, estudio.id),
        ))
    return resultado


async def get_historial_opiniones(
    db: AsyncSession, medico_id: str, limit: int = 50
) -> list[EstudioConOpinionSchema]:
    rows = (await db.execute(
        select(Opinion, Estudio, User.nombre.label("paciente_nombre"))
        .join(Estudio,  Opinion.estudio_id  == Estudio.id)
        .join(Paciente, Estudio.paciente_id == Paciente.id)
        .join(User,     Paciente.user_id    == User.id)
        .where(Opinion.medico_id == medico_id)
        .order_by(desc(Opinion.fecha))
        .limit(limit)
    )).all()

    resultado = []
    for opinion, estudio, paciente_nombre in rows:
        resultado.append(EstudioConOpinionSchema(
            id=estudio.id,
            paciente_id=estudio.paciente_id,
            paciente_nombre=paciente_nombre,
            fecha=estudio.fecha,
            laboratorio=estudio.laboratorio,
            tipo_estudio=estudio.tipo_estudio,
            opinion=opinion.opinion,
            opinion_fecha=opinion.fecha.isoformat(),
            resultados=await _get_resultados(db, estudio.id),
        ))
    return resultado


async def get_alertas_criticas(db: AsyncSession, limit: int = 100) -> list[AlertaCriticaSchema]:
    rows = (await db.execute(
        select(
            Resultado,
            Estudio.id.label("estudio_id"),
            Estudio.paciente_id,
            Estudio.fecha.label("fecha_estudio"),
            User.nombre.label("paciente_nombre"),
        )
        .join(Estudio,  Resultado.estudio_id == Estudio.id)
        .join(Paciente, Estudio.paciente_id  == Paciente.id)
        .join(User,     Paciente.user_id     == User.id)
        .where(Resultado.estatus.in_(["CRITICO", "ALTO"]))
        .order_by(desc(Resultado.estatus))
        .limit(limit)
    )).all()

    return [
        AlertaCriticaSchema(
            estudio_id=row.estudio_id,
            paciente_id=row.paciente_id,
            paciente_nombre=row.paciente_nombre,
            analito=row.Resultado.analito,
            valor_numerico=row.Resultado.valor_numerico,
            unidad=row.Resultado.unidad,
            estatus=row.Resultado.estatus,
            ref_low=row.Resultado.ref_low,
            ref_high=row.Resultado.ref_high,
            fecha_estudio=row.fecha_estudio,
        )
        for row in rows
    ]


async def guardar_opinion(
    db: AsyncSession, estudio_id: str, medico_id: str, texto: str
) -> Opinion:
    existente = (await db.execute(
        select(Opinion).where(
            Opinion.estudio_id == estudio_id,
            Opinion.medico_id  == medico_id,
        )
    )).scalar_one_or_none()

    if existente:
        existente.opinion = texto
        await db.commit()
        await db.refresh(existente)
        return existente

    nueva = Opinion(
        id=str(uuid.uuid4()),
        estudio_id=estudio_id,
        medico_id=medico_id,
        opinion=texto,
    )
    db.add(nueva)
    await db.commit()
    await db.refresh(nueva)
    return nueva