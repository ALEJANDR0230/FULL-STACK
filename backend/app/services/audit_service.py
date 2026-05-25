from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timezone

from app.models.refresh_token import RefreshToken
from app.models.user          import User


async def get_active_sessions(db: AsyncSession) -> list[dict]:
    rows = (await db.execute(
        select(User.nombre, User.correo, RefreshToken.created_at, RefreshToken.expires_at)
        .join(User, RefreshToken.user_id == User.id)
        .where(
            RefreshToken.expires_at > datetime.now(timezone.utc),
            RefreshToken.revoked == False,
        )
        .order_by(desc(RefreshToken.created_at))
    )).all()

    return [
        {
            "usuario":       row.nombre,
            "email":         row.correo,
            "inicio_sesion": row.created_at.isoformat(),
            "expira":        row.expires_at.isoformat(),
        }
        for row in rows
    ]


async def get_recent_logins(db: AsyncSession, limit: int = 50) -> list[dict]:
    rows = (await db.execute(
        select(User.nombre, User.correo, RefreshToken.created_at)
        .join(User, RefreshToken.user_id == User.id)
        .order_by(desc(RefreshToken.created_at))
        .limit(limit)
    )).all()

    return [
        {"usuario": row.nombre, "email": row.correo, "fecha": row.created_at.isoformat()}
        for row in rows
    ]