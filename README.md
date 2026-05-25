# Sistema Médico - Plataforma Integrada

Aplicación full-stack para gestión de estudios médicos con soporte para pacientes, médicos y administradores.

## Características

- Autenticación con JWT y refresh tokens
- Gestión de usuarios (pacientes, médicos, admin)
- Carga y análisis de estudios médicos
- Opiniones médicas en tiempo real
- Panel de administración completo
- Dashboard médico personalizado
- Interfaz de paciente intuitiva
- Rate limiting y validación robusta

## Stack Tecnológico

### Frontend
- **React 19** - UI moderna
- **Vite** - Build tool rápido
- **Tailwind CSS** - Estilos utility-first
- **Recharts** - Visualización de datos
- **Leaflet** - Mapas interactivos

### Backend
- **FastAPI** - Framework moderno de Python
- **SQLAlchemy** - ORM robusto
- **PostgreSQL** - Base de datos confiable
- **JWT** - Autenticación segura
- **Alembic** - Migraciones de BD
- **Slowapi** - Rate limiting

## Quick Start

### Opción 1: Setup Automático

```bash
# Windows
./setup.bat

# Linux/Mac
chmod +x setup.sh
./setup.sh
```

### Opción 2: Setup Manual

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Editar .env con tus credenciales
alembic upgrade head
python create_admin.py
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd Estudio
npm install
cp .env.example .env
npm run dev
```

### Opción 3: Docker Compose

```bash
docker-compose up -d --build

# Crear usuario admin
docker-compose exec backend python create_admin.py
```

## URLs de Acceso

| Servicio | URL Local | Docker |
|----------|-----------|--------|
| Frontend | http://localhost:5173 | http://localhost:3000 |
| Backend API | http://localhost:8000 | http://localhost:8000 |
| Docs API | http://localhost:8000/docs | http://localhost:8000/docs |
| Database | localhost:5433 | localhost:5433 |

## Estructura del Proyecto

```
WEB/
├── Estudio/                 # Frontend React + Vite
│   ├── src/
│   │   ├── pages/          # Páginas (Login, AdminPanel, etc)
│   │   ├── components/     # Componentes reutilizables
│   │   ├── hooks/          # Custom hooks (useAdminPanel, etc)
│   │   └── App.jsx         # Componente raíz
│   ├── services/
│   │   └── api.js          # Capa de servicios API
│   ├── package.json
│   ├── vite.config.js
│   └── Dockerfile
│
├── backend/                 # FastAPI + PostgreSQL
│   ├── app/
│   │   ├── routers/        # Endpoints (auth, admin, medico, paciente)
│   │   ├── models/         # Modelos de BD (User, Estudio, Opinion, etc)
│   │   ├── schemas/        # Schemas Pydantic para validación
│   │   ├── security/       # JWT y autenticación
│   │   ├── dependencies/   # Inyección de dependencias
│   │   ├── main.py         # Aplicación FastAPI
│   │   ├── config.py       # Configuración
│   │   └── database.py     # Conexión a BD
│   ├── alembic/            # Migraciones de BD
│   ├── requirements.txt
│   ├── .env.example
│   ├── Dockerfile
│   └── create_admin.py
│
├── docker-compose.yml      # Orquestación de servicios
├── DEPLOYMENT.md          # Guía de deployment detallada
├── setup.sh / setup.bat   # Scripts de setup
└── .gitignore
```

## Credenciales por Defecto

Después de ejecutar `python create_admin.py`:

- **Email**: admin@sistema.com
- **Contraseña**: admin123
- **Rol**: admin

**Cambiar credenciales en producción**

## API Endpoints

### Autenticación
- `POST /auth/login` - Login
- `POST /auth/register` - Registro paciente
- `GET /auth/me` - Perfil actual
- `POST /auth/refresh` - Renovar token
- `POST /auth/logout` - Logout

### Admin
- `GET /admin/doctors` - Listar médicos
- `POST /admin/doctors` - Crear médico
- `PATCH /admin/doctors/{id}/toggle` - Activar/desactivar médico
- `GET /admin/patients` - Listar pacientes

### Médico
- `GET /medico/patients` - Mis pacientes
- `GET /medico/patients/{id}/estudios` - Estudios de paciente
- `POST /medico/opinion` - Emitir opinión
- `PUT /medico/opinion/{id}` - Actualizar opinión

### Paciente
- `GET /paciente/me` - Mi perfil
- `PATCH /paciente/me` - Actualizar perfil
- `GET /paciente/me/estudios` - Mis estudios
- `POST /paciente/me/estudios` - Subir estudio
- `GET /paciente/me/estudios/{id}/opinion` - Opinión del estudio

## Variables de Ambiente

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

### Backend (.env)
```
DATABASE_URL=postgresql+psycopg://postgres:12345@localhost:5433/sistema_medico
SECRET_KEY=una_clave_segura_de_al_menos_32_caracteres
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
FRONTEND_URL=http://localhost:5173
DEBUG=True
```

## Testing

```bash
# Backend - ejecutar tests
cd backend
pytest

# Frontend - ejecutar linter
cd Estudio
npm run lint
```

## Deployment

Ver [DEPLOYMENT.md](./DEPLOYMENT.md) para instrucciones detalladas sobre:
- Setup de desarrollo local
- Deployment con Docker Compose
- Deployment en producción
- Troubleshooting

## Troubleshooting

### Frontend no conecta al backend
```bash
# Verificar que backend está corriendo
curl http://localhost:8000/health

# Verificar VITE_API_URL en Estudio/.env
VITE_API_URL=http://localhost:8000
```

### Error de conexión a BD
```bash
# Verificar que PostgreSQL está corriendo en 5433
# Editar backend/.env con credenciales correctas
DATABASE_URL=postgresql+psycopg://postgres:12345@localhost:5433/sistema_medico
```

### Puerto en uso
```bash
# Encontrar proceso usando el puerto
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/Mac
```

## Documentación Adicional

- [API Docs (Swagger)](http://localhost:8000/docs) - Disponible en desarrollo
- [ReDoc](http://localhost:8000/redoc) - Documentación alternativa
- [DEPLOYMENT.md](./DEPLOYMENT.md) - Guía de deployment

## Contribuir

1. Crear una rama: `git checkout -b feature/tu-feature`
2. Commit: `git commit -am 'Add feature'`
3. Push: `git push origin feature/tu-feature`
4. Pull Request

## Licencia

MIT License - ver LICENSE para detalles

## Autor

Sistema Médico - Sistema integrado de gestión médica

---

**¿Preguntas o problemas?** Abre un issue o contacta al equipo de desarrollo.