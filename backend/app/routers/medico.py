from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.paciente import Paciente
from app.models.estudio import Estudio
from app.models.opinion import Opinion
from app.schemas.auth import UserOut
from app.schemas.estudio import EstudioOut
from app.schemas.opinion import OpinionCreate, OpinionOut, OpinionUpdate
from app.dependencies.auth import require_role

router = APIRouter(prefix="/medico", tags=["Médico"])

MedicoOnly = Depends(require_role("medico"))


@router.get("/patients", response_model=list[UserOut])
async def list_patients(
    db: AsyncSession = Depends(get_db),
    _: User = MedicoOnly,
):
    result = await db.execute(select(User).where(User.rol == "paciente"))
    return result.scalars().all()


@router.get("/patients/{paciente_id}/estudios", response_model=list[EstudioOut])
async def get_patient_studies(
    paciente_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = MedicoOnly,
):
    result = await db.execute(
        select(Paciente).where(Paciente.user_id == paciente_id)
    )
    paciente = result.scalar_one_or_none()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    result = await db.execute(
        select(Estudio).where(Estudio.paciente_id == paciente.id)
    )
    return result.scalars().all()


# ── Todas las opiniones del médico autenticado ────────────────────────────────
@router.get("/mis-opiniones", response_model=list[OpinionOut])
async def get_mis_opiniones(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("medico")),
):
    result = await db.execute(
        select(Opinion, Estudio, Paciente, User)
        .join(Estudio, Opinion.estudio_id == Estudio.id)
        .join(Paciente, Estudio.paciente_id == Paciente.id)
        .join(User, Paciente.user_id == User.id)
        .where(Opinion.medico_id == current_user.id)
        .order_by(Opinion.fecha.desc())
    )
    rows = result.all()

    return [
        OpinionOut(
            id=row.Opinion.id,
            estudio_id=row.Opinion.estudio_id,
            medico_id=row.Opinion.medico_id,
            opinion=row.Opinion.opinion,
            dieta=row.Opinion.dieta,
            fecha=row.Opinion.fecha,
            paciente_nombre=row.User.nombre,
            tipo_estudio=row.Estudio.tipo_estudio,
            fecha_estudio=row.Estudio.fecha,
        )
        for row in rows
    ]


# ── Opiniones de un estudio específico ───────────────────────────────────────
@router.get("/estudios/{estudio_id}/opiniones", response_model=list[OpinionOut])
async def get_opiniones_estudio(
    estudio_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = MedicoOnly,
):
    result = await db.execute(
        select(Opinion)
        .where(Opinion.estudio_id == estudio_id)
        .order_by(Opinion.fecha.desc())
    )
    return result.scalars().all()


# ── Crear nueva opinión (permite múltiples por estudio) ───────────────────────
@router.post("/opinion", response_model=OpinionOut, status_code=status.HTTP_201_CREATED)
async def give_opinion(
    data: OpinionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("medico")),
):
    result = await db.execute(select(Estudio).where(Estudio.id == data.estudio_id))
    estudio = result.scalar_one_or_none()
    if not estudio:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    # Se permite crear múltiples opiniones para el mismo estudio
    new_opinion = Opinion(
        estudio_id=data.estudio_id,
        medico_id=current_user.id,
        opinion=data.opinion,
        dieta=data.dieta,
    )
    db.add(new_opinion)
    await db.commit()
    await db.refresh(new_opinion)
    return new_opinion


# ── Borrar una opinión ───────────────────────────────────────────────────────
@router.delete("/opinion/{opinion_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_opinion(
    opinion_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("medico")),
):
    result = await db.execute(
        select(Opinion).where(
            Opinion.id == opinion_id,
            Opinion.medico_id == current_user.id,  # solo el autor puede borrar
        )
    )
    opinion = result.scalar_one_or_none()
    if not opinion:
        raise HTTPException(status_code=404, detail="Opinión no encontrada")

    await db.delete(opinion)
    await db.commit()


# ── Editar una opinión existente ──────────────────────────────────────────────
@router.put("/opinion/{opinion_id}", response_model=OpinionOut)
async def update_opinion(
    opinion_id: str,
    data: OpinionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("medico")),
):
    result = await db.execute(
        select(Opinion).where(
            Opinion.id == opinion_id,
            Opinion.medico_id == current_user.id,  # solo el autor
        )
    )
    opinion = result.scalar_one_or_none()
    if not opinion:
        raise HTTPException(status_code=404, detail="Opinión no encontrada")

    opinion.opinion = data.opinion
    if data.dieta is not None:
        opinion.dieta = data.dieta
    await db.commit()
    await db.refresh(opinion)
    return opinion