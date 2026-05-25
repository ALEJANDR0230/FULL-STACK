"""
Script para crear un médico en el sistema.
Ejecutar con: python create_medico.py
"""
import asyncio
import sys
import getpass
import re

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from app.database import AsyncSessionLocal
from app.models.user import User
from app.models.medico import Medico
from app.security.jwt import get_password_hash
from sqlalchemy import select


def validate_email(email: str) -> bool:
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", email))


def pedir_nombre() -> str:
    while True:
        nombre = input("Nombre completo del médico: ").strip()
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


def pedir_telefono() -> str:
    while True:
        telefono = input("Teléfono (opcional, presiona Enter para omitir): ").strip()
        return telefono if telefono else None


async def create_medico():
    print("=" * 40)
    print("      Crear Médico del Sistema")
    print("=" * 40)
    print("  (Ctrl+C para cancelar en cualquier momento)\n")

    nombre = pedir_nombre()
    correo = pedir_correo()
    password = pedir_password()
    telefono = pedir_telefono()

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.correo == correo))
        if result.scalar_one_or_none():
            print(f"\n❌ Ya existe un usuario con el correo {correo}")
            return

        medico_user = User(
            nombre=nombre,
            correo=correo,
            password_hash=get_password_hash(password),
            telefono=telefono,
            rol="medico",
            activo=True,
        )
        session.add(medico_user)
        await session.flush()

        # Crear registro en tabla medicos
        medico = Medico(user_id=medico_user.id)
        session.add(medico)
        await session.commit()

        print()
        print("✅ Médico creado exitosamente")
        print(f"   Nombre:  {nombre}")
        print(f"   Correo:  {correo}")
        print(f"   Teléfono: {telefono or '(no proporcionado)'}")
        print(f"   Rol:     medico")


if __name__ == "__main__":
    try:
        asyncio.run(create_medico())
    except KeyboardInterrupt:
        print("\n\nCancelado.")
