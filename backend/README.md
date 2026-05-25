# Sistema Médico — Backend API v2.0

## Estructura del Proyecto

```
sistema_medico_backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # Entrada principal FastAPI
│   ├── config.py            # Variables de entorno
│   ├── database.py          # Engine y sesión SQLAlchemy
│   ├── models/
│   │   ├── __init__.py      # Importa todos los modelos (importante para Alembic)
│   │   ├── user.py          # Tabla users (admin, medico, paciente)
│   │   ├── medico.py        # Datos propios del médico
│   │   ├── paciente.py      # Datos propios del paciente
│   │   ├── estudio.py       # Estudios de laboratorio
│   │   ├── resultado.py     # Resultados por analito
│   │   ├── opinion.py       # Opinión médica por estudio
│   │   └── refresh_token.py # Refresh tokens (revocables)
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── medico.py
│   │   ├── paciente.py
│   │   ├── estudio.py
│   │   └── opinion.py
│   ├── routers/
│   │   ├── auth.py          # /auth/register, /login, /refresh, /logout, /me
│   │   ├── admin.py         # /admin/doctors, /admin/patients
│   │   ├── medico.py        # /medico/patients, /medico/opinion
│   │   └── paciente.py      # /paciente/me, /me/estudios, /me/estudios/{id}/opinion
│   ├── security/
│   │   └── jwt.py           # JWT, bcrypt
│   └── dependencies/
│       └── auth.py          # get_current_user, require_role()
├── alembic/
│   └── env.py               # Configurado para async + inyección de .env
├── alembic.ini
├── create_admin.py
├── requirements.txt
└── .env.example
```

## Instalación Paso a Paso

### 1. Crear entorno virtual e instalar dependencias

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configurar variables de entorno

```bash
# Copiar el ejemplo y editar
copy .env.example .env     # Windows
cp .env.example .env       # Linux/Mac
```

Editar `.env`:
```env
DATABASE_URL=postgresql+psycopg://postgres:TU_PASSWORD@localhost:5433/sistema_medico
SECRET_KEY=una_clave_muy_larga_y_aleatoria_de_al_menos_32_caracteres
```

### 3. Crear la base de datos en PostgreSQL

```sql
CREATE DATABASE sistema_medico;
```

### 4. Inicializar Alembic (solo la primera vez)

```bash
# Si alembic/ ya está en el proyecto, omite el init
alembic init alembic
```

### 5. Crear y aplicar la migración inicial

```bash
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### 6. Crear el primer administrador

```bash
python create_admin.py
```

### 7. Levantar el servidor

```bash
uvicorn app.main:app --reload --port 8000
```

Documentación interactiva: http://localhost:8000/docs

## Endpoints Disponibles

| Método | Ruta | Acceso | Descripción |
|--------|------|--------|-------------|
| POST | /auth/register | Público | Registro de pacientes |
| POST | /auth/login | Público | Login (devuelve tokens) |
| POST | /auth/refresh | Público | Renovar access token |
| POST | /auth/logout | Autenticado | Revocar refresh token |
| GET | /auth/me | Autenticado | Perfil propio |
| GET | /admin/doctors | Admin | Listar médicos |
| POST | /admin/doctors | Admin | Crear médico |
| PATCH | /admin/doctors/{id}/toggle | Admin | Activar/desactivar médico |
| GET | /admin/patients | Admin | Listar pacientes |
| GET | /medico/patients | Médico | Ver todos los pacientes |
| GET | /medico/patients/{id}/estudios | Médico | Ver estudios de un paciente |
| POST | /medico/opinion | Médico | Emitir opinión sobre estudio |
| PUT | /medico/opinion/{id} | Médico | Actualizar opinión propia |
| GET | /paciente/me | Paciente | Ver perfil |
| PATCH | /paciente/me | Paciente | Actualizar perfil |
| GET | /paciente/me/estudios | Paciente | Ver mis estudios |
| POST | /paciente/me/estudios | Paciente | Subir estudio |
| GET | /paciente/me/estudios/{id}/opinion | Paciente | Ver opinión de un estudio |

## Checklist para Producción

- [ ] `echo=False` en `database.py`
- [ ] `SECRET_KEY` de al menos 32 caracteres aleatorios
- [ ] `FRONTEND_URL` con tu dominio real (no localhost)
- [ ] HTTPS con Let's Encrypt
- [ ] Backups automáticos de PostgreSQL
- [ ] Variables de entorno del sistema (no archivo .env)
