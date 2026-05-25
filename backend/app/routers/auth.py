from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.paciente import Paciente
from app.models.refresh_token import RefreshToken
from app.schemas.auth import UserCreate, UserLogin, Token, TokenRefresh, UserOut
from app.security.jwt import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.config import get_settings
from app.dependencies.auth import get_current_active_user
from app.logger import logger
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter(prefix="/auth", tags=["Autenticación"])
settings = get_settings()

# El limiter usa la misma key_func que main.py — slowapi lo conecta vía app.state.limiter
limiter = Limiter(key_func=get_remote_address)


async def _save_refresh_token(db: AsyncSession, user_id: str, token: str):
    """Helper para guardar un refresh token en la BD."""
    expires = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    db.add(RefreshToken(user_id=user_id, token=token, expires_at=expires))
    await db.commit()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    # Verificar si el correo ya existe
    result = await db.execute(select(User).where(User.correo == user_data.correo))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="El correo ya está registrado")

    new_user = User(
        nombre=user_data.nombre,
        correo=user_data.correo,
        password_hash=get_password_hash(user_data.password),
        telefono=user_data.telefono,
        rol=user_data.rol,
    )
    db.add(new_user)
    await db.flush()  # Para obtener el ID antes del commit

    # Si es paciente, crear registro en tabla pacientes
    if user_data.rol == "paciente":
        db.add(Paciente(user_id=new_user.id))

    await db.commit()
    await db.refresh(new_user)

    access_token = create_access_token({"sub": new_user.id, "rol": new_user.rol})
    refresh_token = create_refresh_token({"sub": new_user.id})
    await _save_refresh_token(db, new_user.id, refresh_token)

    return {"access_token": access_token, "refresh_token": refresh_token}


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")  # ← Rate limit real: máx 5 intentos/minuto por IP
async def login(request: Request, user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    # request es obligatorio como primer parámetro para que slowapi pueda leer la IP
    result = await db.execute(select(User).where(User.correo == user_data.correo))
    db_user = result.scalar_one_or_none()

    if not db_user or not verify_password(user_data.password, db_user.password_hash):
        logger.warning("login_failed | correo=%s ip=%s", user_data.correo, request.client.host)
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    if not db_user.activo:
        logger.warning("login_inactive | correo=%s", user_data.correo)
        raise HTTPException(status_code=400, detail="Usuario inactivo")

    access_token = create_access_token({"sub": db_user.id, "rol": db_user.rol})
    refresh_token = create_refresh_token({"sub": db_user.id})
    await _save_refresh_token(db, db_user.id, refresh_token)

    logger.info("login_ok | user_id=%s rol=%s", db_user.id, db_user.rol)
    return {"access_token": access_token, "refresh_token": refresh_token}


@router.post("/refresh", response_model=Token)
async def refresh(token_data: TokenRefresh, db: AsyncSession = Depends(get_db)):
    payload = decode_token(token_data.refresh_token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Token inválido")

    user_id = payload["sub"]

    # Buscar el token en la BD, verificar que no esté revocado ni expirado
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token == token_data.refresh_token,
            RefreshToken.revoked == False,  # noqa: E712
        )
    )
    stored = result.scalar_one_or_none()

    if not stored:
        raise HTTPException(status_code=401, detail="Refresh token inválido o revocado")

    if stored.expires_at < datetime.now(timezone.utc):
        stored.revoked = True
        await db.commit()
        raise HTTPException(status_code=401, detail="Refresh token expirado")

    # Revocar el token anterior (rotación de tokens)
    stored.revoked = True

    # Obtener el usuario para incluir el rol en el nuevo token
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()

    new_access = create_access_token({"sub": user_id, "rol": user.rol if user else "paciente"})
    new_refresh = create_refresh_token({"sub": user_id})

    expires = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    db.add(RefreshToken(user_id=user_id, token=new_refresh, expires_at=expires))
    await db.commit()

    return {"access_token": new_access, "refresh_token": new_refresh}


@router.post("/logout")
async def logout(
    token_data: TokenRefresh,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Revoca el refresh token del usuario (cierre de sesión)."""
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token == token_data.refresh_token,
            RefreshToken.user_id == current_user.id,
        )
    )
    stored = result.scalar_one_or_none()
    if stored:
        stored.revoked = True
        await db.commit()
    return {"message": "Sesión cerrada correctamente"}


@router.get("/me", response_model=UserOut)
async def me(current_user: User = Depends(get_current_active_user)):
    return current_user
