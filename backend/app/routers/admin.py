from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from app.database import get_db
from app.models.user import User
from app.models.medico import Medico
from app.schemas.medico import MedicoCreate, MedicoOut, MedicoUpdate
from app.schemas.auth import UserOut
from app.security.jwt import get_password_hash
from app.dependencies.auth import require_role

router = APIRouter(prefix="/admin", tags=["Admin"])

AdminOnly = Depends(require_role("admin"))


@router.get("/doctors", response_model=list[MedicoOut])
async def list_doctors(
    db: AsyncSession = Depends(get_db),
    _: User = AdminOnly,
):
    result = await db.execute(
        select(User)
        .where(User.rol == "medico")
        .options(joinedload(User.medico))
    )
    doctors = result.unique().scalars().all()

    return [
        MedicoOut(
            id=doc.id,
            nombre=doc.nombre,
            correo=doc.correo,
            telefono=doc.telefono,
            rol=doc.rol,
            activo=doc.activo,
            cedula_profesional=doc.medico.cedula_profesional if doc.medico else None,
            especialidad=doc.medico.especialidad if doc.medico else None,
        )
        for doc in doctors
    ]


@router.post("/doctors", response_model=MedicoOut, status_code=status.HTTP_201_CREATED)
async def create_doctor(
    data: MedicoCreate,
    db: AsyncSession = Depends(get_db),
    _: User = AdminOnly,
):
    result = await db.execute(select(User).where(User.correo == data.correo))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="El correo ya está registrado")

    new_user = User(
        nombre=data.nombre,
        correo=data.correo,
        password_hash=get_password_hash(data.password),
        telefono=data.telefono,
        rol="medico",
    )
    db.add(new_user)
    await db.flush()

    new_medico = Medico(
        user_id=new_user.id,
        cedula_profesional=data.cedula_profesional,
        especialidad=data.especialidad,
    )
    db.add(new_medico)
    await db.commit()
    await db.refresh(new_user)
    await db.refresh(new_medico)

    return MedicoOut(
        id=new_user.id,
        nombre=new_user.nombre,
        correo=new_user.correo,
        telefono=new_user.telefono,
        rol=new_user.rol,
        activo=new_user.activo,
        cedula_profesional=new_medico.cedula_profesional,
        especialidad=new_medico.especialidad,
    )


@router.put("/doctors/{doctor_id}", response_model=MedicoOut)
async def update_doctor(
    doctor_id: str,
    data: MedicoUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = AdminOnly,
):
    result = await db.execute(
        select(User)
        .where(User.id == doctor_id, User.rol == "medico")
        .options(joinedload(User.medico))
    )
    doctor = result.unique().scalar_one_or_none()
    if not doctor:
        raise HTTPException(status_code=404, detail="Médico no encontrado")

    if data.correo   is not None: doctor.correo   = data.correo
    if data.telefono is not None: doctor.telefono = data.telefono
    if data.password is not None: doctor.password_hash = get_password_hash(data.password)

    await db.commit()
    await db.refresh(doctor)

    return MedicoOut(
        id=doctor.id,
        nombre=doctor.nombre,
        correo=doctor.correo,
        telefono=doctor.telefono,
        rol=doctor.rol,
        activo=doctor.activo,
        cedula_profesional=doctor.medico.cedula_profesional if doctor.medico else None,
        especialidad=doctor.medico.especialidad if doctor.medico else None,
    )


@router.patch("/doctors/{doctor_id}/toggle")
async def toggle_doctor_status(
    doctor_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = AdminOnly,
):
    result = await db.execute(
        select(User).where(User.id == doctor_id, User.rol == "medico")
    )
    doctor = result.scalar_one_or_none()
    if not doctor:
        raise HTTPException(status_code=404, detail="Médico no encontrado")

    doctor.activo = not doctor.activo
    await db.commit()
    return {"id": doctor.id, "activo": doctor.activo}


@router.get("/patients", response_model=list[UserOut])
async def list_patients(
    db: AsyncSession = Depends(get_db),
    _: User = AdminOnly,
):
    result = await db.execute(select(User).where(User.rol == "paciente"))
    return result.scalars().all()