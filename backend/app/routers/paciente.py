from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.paciente import Paciente
from app.models.estudio import Estudio
from app.models.resultado import Resultado
from app.schemas.paciente import PacienteUpdate, PacienteOut
from app.schemas.estudio import EstudioCreate, EstudioOut
from app.schemas.opinion import OpinionOut
from app.models.opinion import Opinion
from app.dependencies.auth import require_role, get_current_active_user

router = APIRouter(prefix="/paciente", tags=["Paciente"])

PacienteOnly = Depends(require_role("paciente"))


@router.get("/me", response_model=PacienteOut)
async def get_my_profile(current_user: User = Depends(get_current_active_user)):
    return PacienteOut(
        id=current_user.id,
        nombre=current_user.nombre,
        correo=current_user.correo,
        telefono=current_user.telefono,
    )


@router.patch("/me", response_model=PacienteOut)
async def update_my_profile(
    data: PacienteUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("paciente")),
):
    result = await db.execute(
        select(Paciente).where(Paciente.user_id == current_user.id)
    )
    paciente = result.scalar_one_or_none()
    if not paciente:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")

    if data.fecha_nacimiento is not None:
        paciente.fecha_nacimiento = data.fecha_nacimiento
    if data.sexo is not None:
        paciente.sexo = data.sexo
    if data.cedula is not None:
        paciente.cedula = data.cedula

    await db.commit()
    await db.refresh(paciente)

    return PacienteOut(
        id=current_user.id,
        nombre=current_user.nombre,
        correo=current_user.correo,
        telefono=current_user.telefono,
        fecha_nacimiento=paciente.fecha_nacimiento,
        sexo=paciente.sexo,
    )


@router.get("/me/estudios", response_model=list[EstudioOut])
async def get_my_studies(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("paciente")),
):
    result = await db.execute(
        select(Paciente).where(Paciente.user_id == current_user.id)
    )
    paciente = result.scalar_one_or_none()
    if not paciente:
        return []

    result = await db.execute(
        select(Estudio).where(Estudio.paciente_id == paciente.id)
    )
    return result.scalars().all()


@router.post("/me/estudios", response_model=EstudioOut, status_code=status.HTTP_201_CREATED)
async def upload_study(
    data: EstudioCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("paciente")),
):
    result = await db.execute(
        select(Paciente).where(Paciente.user_id == current_user.id)
    )
    paciente = result.scalar_one_or_none()
    if not paciente:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")

    new_estudio = Estudio(
        paciente_id=paciente.id,
        fecha=data.fecha,
        laboratorio=data.laboratorio,
        tipo_estudio=data.tipo_estudio,
    )
    db.add(new_estudio)
    await db.flush()

    for r in data.resultados:
        db.add(
            Resultado(
                estudio_id=new_estudio.id,
                analito=r.analito,
                valor_numerico=r.valor_numerico,
                unidad=r.unidad,
                estatus=r.estatus,
                ref_low=r.ref_low,
                ref_high=r.ref_high,
            )
        )

    await db.commit()
    await db.refresh(new_estudio)
    return new_estudio


@router.delete("/me/estudios/{estudio_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_study(
    estudio_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("paciente")),
):
    result = await db.execute(
        select(Paciente).where(Paciente.user_id == current_user.id)
    )
    paciente = result.scalar_one_or_none()
    if not paciente:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")

    result = await db.execute(
        select(Estudio).where(
            Estudio.id == estudio_id,
            Estudio.paciente_id == paciente.id,
        )
    )
    estudio = result.scalar_one_or_none()
    if not estudio:
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    await db.delete(estudio)
    await db.commit()


# ── Devuelve TODAS las opiniones del estudio, ordenadas de más nueva a más antigua ──
@router.get("/me/estudios/{estudio_id}/opinion", response_model=list[OpinionOut])
async def get_opinion_for_study(
    estudio_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("paciente")),
):
    # Verifica que el estudio pertenece a este paciente
    result = await db.execute(
        select(Paciente).where(Paciente.user_id == current_user.id)
    )
    paciente = result.scalar_one_or_none()
    if not paciente:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")

    result = await db.execute(
        select(Estudio).where(
            Estudio.id == estudio_id,
            Estudio.paciente_id == paciente.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Estudio no encontrado")

    # Trae todas las opiniones ordenadas por fecha descendente
    result = await db.execute(
        select(Opinion)
        .where(Opinion.estudio_id == estudio_id)
        .order_by(Opinion.fecha.desc())
    )
    opiniones = result.scalars().all()

    if not opiniones:
        raise HTTPException(
            status_code=404, detail="Este estudio aún no tiene opinión médica"
        )

    return opiniones