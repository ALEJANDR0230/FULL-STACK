"""
Script para crear el primer administrador del sistema.
Ejecutar con: python create_admin.py
"""
import asyncio
import sys
import getpass
import re

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from app.database import AsyncSessionLocal  # noqa: E402
from app.models.user import User            # noqa: E402
from app.security.jwt import get_password_hash  # noqa: E402
from sqlalchemy import select               # noqa: E402


def validate_email(email: str) -> bool:
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", email))


def pedir_nombre() -> str:
    while True:
        nombre = input("Nombre completo: ").strip()
        if nombre:
            return nombre
        print("  ⚠ El nombre no puede estar vacío, intenta de nuevo.")


def pedir_correo() -> str:
    while True:
        correo = input("Correo electrónico: ").strip()
        if validate_email(correo):
            return correo
        print("  ⚠ Correo inválido, intenta de nuevo.")


def pedir_password() -> str:
    while True:
        password = getpass.getpass("Contraseña (mín. 8 caracteres): ")
        if len(password) < 8:
            print("  ⚠ La contraseña debe tener al menos 8 caracteres, intenta de nuevo.")
            continue
        confirmacion = getpass.getpass("Confirmar contraseña: ")
        if password != confirmacion:
            print("  ⚠ Las contraseñas no coinciden, intenta de nuevo.")
            continue
        return password


async def create_first_admin():
    print("=" * 40)
    print("   Crear Administrador del Sistema")
    print("=" * 40)
    print("  (Ctrl+C para cancelar en cualquier momento)\n")

    nombre   = pedir_nombre()
    correo   = pedir_correo()
    password = pedir_password()

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.correo == correo))
        if result.scalar_one_or_none():
            print(f"\n❌ Ya existe un usuario con el correo {correo}")
            return

        admin = User(
            nombre=nombre,
            correo=correo,
            password_hash=get_password_hash(password),
            rol="admin",
            activo=True,
        )
        session.add(admin)
        await session.commit()

        print()
        print("✅ Administrador creado exitosamente")
        print(f"   Nombre: {nombre}")
        print(f"   Correo: {correo}")
        print(f"   Rol:    admin")


if __name__ == "__main__":
    try:
        asyncio.run(create_first_admin())
    except KeyboardInterrupt:
        print("\n\nCancelado.")
