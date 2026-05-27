# ESTRUCTURA COMPLETA DEL PROYECTO - Sistema Médico

**Fecha de análisis:** 26 de Mayo de 2026  
**Tipo de proyecto:** Full-Stack (FastAPI + React 19)  
**Base de datos:** PostgreSQL con SQLAlchemy  
**Versión Backend:** 2.0.0

---

## VISIÓN GENERAL

Es un **Sistema de Gestión Médica** con 3 roles de usuario:
- **Paciente**: Sube/visualiza estudios de laboratorio, ve opiniones de médicos
- **Médico**: Revisa estudios de pacientes, emite opiniones (múltiples por estudio), recomendaciones dietéticas, historial personal
- **Admin**: Gestiona médicos (crear, editar, activar/desactivar), monitorea actividad del sistema

---

# ESTRUCTURA DEL PROYECTO

```
WEB/
├── backend/              ← API REST (FastAPI)
├── Estudio/             ← Frontend (React 19 + Vite)
└── README.md
```

---

# BACKEND - FastAPI + PostgreSQL

## Ubicación: `/backend`

### **Estructura Base**
```
backend/
├── app/                 ← Lógica principal
│   ├── __init__.py
│   ├── main.py         ← Servidor FastAPI (punto de entrada)
│   ├── config.py       ← Variables de entorno
│   ├── database.py     ← Conexión SQLAlchemy async
│   ├── logger.py       ← Sistema de logs
│   ├── models/         ← Tablas de base de datos
│   ├── schemas/        ← Validación Pydantic (DTOs)
│   ├── routers/        ← Endpoints API
│   ├── security/       ← JWT, autenticación
│   ├── dependencies/   ← Inyección de dependencias
│   └── services/       ← Lógica de negocio
├── alembic/            ← Migraciones de BD
├── create_admin.py     ← Script para crear admin inicial
├── requirements.txt    ← Dependencias Python
├── .env                ← Variables de entorno
└── venv/               ← Virtual environment
```

---

## BASE DE DATOS (Models)

**Archivo:** `/backend/app/models/`

### **Tablas y Relaciones**

#### 1. **User** (`user.py`)
**Tabla:** `users`
```
id (UUID, PK)
nombre (String)
correo (String, UNIQUE, INDEX)
password_hash (String)
telefono (String, nullable)
rol (String) → 'admin' | 'medico' | 'paciente'
activo (Boolean, default=True)
created_at (DateTime, auto)
updated_at (DateTime, auto)

RELACIONES:
├── medico (1:1) → referencia a tabla medicos
├── paciente (1:1) → referencia a tabla pacientes
├── refresh_tokens (1:N) → tokens de renovación
└── opiniones (1:N) → opiniones médicas
```

#### 2. **Paciente** (`paciente.py`)
**Tabla:** `pacientes`
```
id (UUID, PK)
user_id (FK → users.id, UNIQUE)
fecha_nacimiento (String, nullable) → DD/MM/YYYY
sexo (String, nullable)
cedula (String, nullable)

RELACIONES:
├── user (1:1) ← back_populates User.paciente
└── estudios (1:N) → lista de estudios médicos
```

#### 3. **Medico** (`medico.py`)
**Tabla:** `medicos`
```
id (UUID, PK)
user_id (FK → users.id, UNIQUE)
cedula_profesional (String, nullable, UNIQUE)
especialidad (String, nullable)

RELACIONES:
└── user (1:1) ← back_populates User.medico
```

#### 4. **Estudio** (`estudio.py`)
**Tabla:** `estudios`
```
id (UUID, PK)
paciente_id (FK → pacientes.id)
fecha (String) → DD/MM/YYYY
laboratorio (String, nullable)
tipo_estudio (String, nullable)
created_at (DateTime, auto)

RELACIONES:
├── paciente (N:1) ← back_populates Paciente.estudios
├── resultados (1:N) → análisis/resultados individuales
└── opiniones (1:N) → múltiples opiniones de médicos [CAMBIO: ahora 1:N, no 1:1]
```

#### 5. **Resultado** (`resultado.py`)
**Tabla:** `resultados`
```
id (UUID, PK)
estudio_id (FK → estudios.id)
analito (String) → nombre del análisis (e.g., "Glucosa")
valor_numerico (Float, nullable)
unidad (String, nullable) → e.g., "mg/dL"
estatus (String) → 'normal' | 'alto' | 'bajo'
ref_low (Float, nullable) → rango ref. mínimo
ref_high (Float, nullable) → rango ref. máximo

RELACIONES:
└── estudio (N:1) ← back_populates Estudio.resultados
```

#### 6. **Opinion** (`opinion.py`)
**Tabla:** `opiniones`
```
id (UUID, PK)
estudio_id (FK → estudios.id) [CAMBIO: SIN unique=True, permite múltiples opiniones]
medico_id (FK → users.id)
opinion (Text) → análisis/recomendaciones del médico
dieta (String, nullable) [NUEVO: clave de dieta recomendada]
fecha (DateTime, auto)

RELACIONES:
├── estudio (N:1) ← back_populates Estudio.opiniones [CAMBIO: ahora N:1]
└── medico (N:1) → referencia al User (médico)
```

#### 7. **RefreshToken** (`refresh_token.py`)
**Tabla:** `refresh_tokens`
```
id (UUID, PK)
user_id (FK → users.id)
token (String, UNIQUE)
expires_at (DateTime)
revoked (Boolean, default=False)
created_at (DateTime, auto)

RELACIONES:
└── user (N:1) ← back_populates User.refresh_tokens
```

---

## CONFIGURACIÓN

### **config.py**
```python
DATABASE_URL          → PostgreSQL connection string
SECRET_KEY            → Clave para JWT (min 32 caracteres)
ALGORITHM             → "HS256" (algoritmo JWT)
ACCESS_TOKEN_EXPIRE_MINUTES  → 30 minutos
REFRESH_TOKEN_EXPIRE_DAYS    → 7 días
FRONTEND_URL          → URL del frontend (CORS)
DEBUG                 → True/False
```

### **database.py**
```
- SQLAlchemy async engine
- AsyncSessionLocal → generador de sesiones
- Base → clase base para modelos ORM
- get_db() → dependencia FastAPI para inyectar sesión
```

---

## SEGURIDAD

### **security/jwt.py**
```
- pwd_context: bcrypt con 12 rounds
- verify_password(plain, hashed) → verifica contraseña
- get_password_hash(password) → genera hash bcrypt
- create_access_token(data) → genera JWT (30 min)
- create_refresh_token(data) → genera JWT (7 días)
- decode_token(token) → valida y decodifica JWT
```

### **dependencies/auth.py**
```
- get_current_active_user() → extrae usuario del JWT
- require_role(role) → valida que el usuario tenga ese rol
```

---

## ENDPOINTS API

### **Archivo:** `/backend/app/routers/`

#### **auth.py** - Autenticación
```
POST   /auth/register           → Crear cuenta (devuelve tokens)
POST   /auth/login              → Iniciar sesión
POST   /auth/refresh            → Renovar access_token
POST   /auth/logout             → Revocar refresh_token
GET    /auth/me                 → Perfil del usuario actual
```

#### **paciente.py** - Panel de Paciente
```
GET    /paciente/me             → Obtener perfil personal
PATCH  /paciente/me             → Actualizar datos (fecha_nac, sexo, cédula)
GET    /paciente/me/estudios    → Listar mis estudios
POST   /paciente/me/estudios    → Subir nuevo estudio
DELETE /paciente/me/estudios/{id} → [NUEVO] Eliminar estudio personal
GET    /paciente/me/estudios/{id}/opinion → [CAMBIO] Ver TODAS las opiniones del estudio (lista de OpinionOut[])
```

#### **medico.py** - Panel de Médico
```
GET    /medico/patients                      → Listar todos los pacientes
GET    /medico/patients/{id}/estudios        → Ver estudios de un paciente
GET    /medico/mis-opiniones                 → [NUEVO] Historial de opiniones del médico autenticado
GET    /medico/estudios/{estudio_id}/opiniones → [NUEVO] Todas las opiniones de un estudio específico
POST   /medico/opinion                       → Crear opinión sobre estudio (permite múltiples por estudio)
PUT    /medico/opinion/{id}                  → [NUEVO] Actualizar opinión existente
DELETE /medico/opinion/{id}                  → [NUEVO] Eliminar opinión propia
```

#### **admin.py** - Panel Admin
```
GET    /admin/doctors                → Listar médicos
POST   /admin/doctors               → Crear médico
PUT    /admin/doctors/{id}          → [NUEVO] Editar médico (correo, teléfono, contraseña)
PATCH  /admin/doctors/{id}/toggle   → Activar/desactivar médico
GET    /admin/patients              → Listar pacientes
```

#### **admin_dashboard.py** - Dashboards
```
GET    /admin-dashboard/*       → Estadísticas, actividad, auditoría
```

#### **medico_dashboard.py** - Dashboards
```
GET    /medico-dashboard/*      → Estadísticas del médico
```

---

## VALIDACIÓN DE DATOS (Schemas)

### **Archivo:** `/backend/app/schemas/`

- **auth.py**: `UserCreate`, `UserLogin`, `Token`, `TokenRefresh`, `UserOut`
- **paciente.py**: `PacienteUpdate`, `PacienteOut`
- **estudio.py**: `EstudioCreate`, `EstudioOut`
- **opinion.py**: `OpinionCreate`, `OpinionUpdate` [NUEVO], `OpinionOut` (con campos enriquecidos)
- **medico.py**: `MedicoCreate`, `MedicoUpdate` [NUEVO], `MedicoOut`
- **dashboard.py**: `DashboardStats`, `ActividadReciente`, `AlertaClinica`, `MedicoActivo`, `EstudioReciente`
- **medico_dashboard.py**: `MedicoStatsSchema`, `EstudioPendienteSchema`, `EstudioConOpinionSchema`, `AlertaCriticaSchema`

---

## SERVICIOS DE NEGOCIO

### **Archivo:** `/backend/app/services/`

- **dashboard_service.py**: Cálculo de estadísticas para admin
- **medico_dashboard_service.py**: Estadísticas del médico
- **audit_service.py**: Registro de auditoría

---

## LOGGER

**Archivo:** `logger.py`
```
- Sistema de logging centralizado
- Registra requests, errores, validaciones
- Niveles: INFO, WARNING, ERROR
```

---

# FRONTEND - React 19 + Vite

## Ubicación: `/Estudio`

### **Estructura Base**
```
Estudio/
├── src/                    ← Código fuente
│   ├── main.jsx           ← Punto de entrada React
│   ├── App.jsx            ← Componente raíz con rutas
│   ├── index.css          ← Estilos globales
│   ├── pages/             ← Páginas completas
│   ├── components/        ← Componentes reutilizables
│   ├── hooks/             ← Custom hooks
│   ├── services/          ← Llamadas a API
│   ├── constantes/        ← Catálogos y constantes
│   ├── estilos/           ← Clases de Tailwind
│   ├── assets/            ← Imágenes, fuentes
│   └── data/              ← Datos estáticos (vacío)
├── public/                ← Archivos estáticos
├── vite.config.js         ← Configuración Vite
├── tailwind.config.js     ← Tailwind CSS
├── postcss.config.js      ← PostCSS
├── package.json           ← Dependencias
├── .env                   ← Variables de entorno
└── index.html            ← HTML base
```

---

## PRINCIPALES TECNOLOGÍAS

```
# Backend
fastapi==0.115.0
sqlalchemy[asyncio]==2.0.36
psycopg[binary]==3.2.3
alembic==1.13.3
pydantic[email]==2.9.2
pydantic-settings==2.5.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
slowapi==0.1.9                      ← Rate limiting

# Frontend
react: ^19.2.5
react-dom: ^19.2.5
react-router-dom: ^7.15.1
recharts: ^3.8.1
react-leaflet: ^5.0.0
leaflet: ^1.9.4
tailwindcss: ^3.4.19
vite: ^8.0.10
```

---

## PÁGINAS (Routes)

### **Archivo:** `/src/pages/`

#### **login.jsx**
- Página de inicio de sesión
- Validación de email y contraseña
- Manejo de errores
- Toggle mostrar/ocultar contraseña
- Redirección a registro

#### **Registro.jsx**
- Formulario de registro de paciente
- Validación de campos
- Creación de usuario en backend
- Redirección a login después de éxito

#### **PacientePanel.jsx** (PRINCIPAL)
- Dashboard principal del paciente
- Tablas de navegación (Resultados, Tendencias, PDFs, Clínicas, Perfil)
- Listado de estudios
- Gráficas de tendencia
- Mapa de clínicas
- Historial de PDFs
- Edición de perfil
- Subida de nuevos estudios

#### **MedicoPanel.jsx** (ACTUALIZADO)
- Dashboard del médico con navegación lateral
- Sección "Pacientes": listado de pacientes con acceso a sus estudios
- [NUEVO] Sección "Dashboard": estadísticas personales del médico
- Interfaz para emitir opiniones con recomendaciones dietéticas
- [NUEVO] Historial de todas sus opiniones
- [NUEVO] Funcionalidad de editar/borrar propias opiniones
- [NUEVO] Alertas críticas de valores fuera de rango

#### **AdminPanel.jsx**
- Dashboard administrativo
- Estadísticas del sistema
- Gestión de médicos: crear, editar, activar/desactivar [ACTUALIZADO]
- Monitoreo de actividad
- Sesiones activas
- Estudios recientes

#### **Subrutas de Paciente** (`/paciente/`)
- `NavPestanas.jsx`: Navegación por pestañas
- `InfoEstudio.jsx`: Info general del estudio
- `ResumenEstudio.jsx`: Resumen ejecutivo
- `ResultadoSangre.jsx`: Tabla de resultados
- `OpinionMedico.jsx`: Opinión del médico
- `SeccionDieta.jsx`: Recomendaciones dietéticas
- `SinEstudios.jsx`: Pantalla cuando no hay estudios

---

## COMPONENTES REUTILIZABLES

### **Archivo:** `/src/components/`

#### **Generales**
- **GraficaTendencia.jsx**: Gráfico de tendencia (Recharts)
- **HistorialPDFs.jsx**: Lista de archivos descargables
- **MapaClinicas.jsx**: Mapa de ubicación (Leaflet)
- **PerfilPaciente.jsx**: Tarjeta de perfil del usuario
- **SubirPDF.jsx**: Componente para subir archivo

#### **Admin** (`/admin/`)
- **DashboardStats.jsx**: Estadísticas principales
- **ActividadReciente.jsx**: Log de actividad
- **AlertasClinicas.jsx**: Alertas del sistema
- **EstudiosRecientes.jsx**: Últimos estudios cargados
- **MedicosActivos.jsx**: Tabla de médicos
- **SesionesActivas.jsx**: Sesiones de usuarios online

#### **Médico** (`/medico/`)
- **MedicoDashboard.jsx**: Panel principal del médico con pestañas: Pendientes, Alertas, Historial
- **EstudiosPendientes.jsx**: Cola de estudios a revisar
- **AlertasCriticas.jsx**: Valores críticos de pacientes

---

## CUSTOM HOOKS

### **Archivo:** `/src/hooks/`

#### **usePaciente.js**
```javascript
// Carga datos del paciente y opiniones de médicos
{
  datos,                    // Perfil del paciente
  cargando,                // Estado de carga
  error,                   // Mensaje de error
  estudios,                // Array de estudios
  dieta,                   // [NUEVO] Dieta más reciente de todas las opiniones
  cargarDatos(),           // Fn para recargar
  eliminarEstudio(id),     // Fn para borrar estudio
  actualizarPerfil(data),  // Fn para actualizar perfil
}
```

#### **useMedicoPanel.js**
```javascript
// Gestión de pacientes, estudios y opiniones (ahora con edición)
{
  pacientes,
  estudios,
  opinionesEstudio,        // [CAMBIO] Ahora es lista de opiniones
  misOpiniones,            // [NUEVO] Historial de opiniones del médico
  editandoOpinionId,       // [NUEVO] ID de opinión en edición
  textoEdicion,            // [NUEVO] Texto siendo editado
  cargarPacientes(),
  cargarMisOpiniones(),    // [NUEVO]
  emitirOpinion(estudioId, opinion, dieta),
  iniciarEdicion(op),      // [NUEVO]
  cancelarEdicion(),       // [NUEVO]
  guardarEdicion(id, dietaKey), // [NUEVO]
  borrarOpinion(id),       // [NUEVO]
}
```

---

## SERVICIOS (API)

### **Archivo:** `/src/services/api.js`

```javascript
// Base URL
API_BASE = "http://localhost:8000"

// Funciones principales
getToken()                    // Obtiene JWT del localStorage
apiFetch(endpoint, options)   // Fetch con JWT automático
manejarRespuesta(response)    // Parsea respuesta JSON
renovarToken()                // Renueva access_token con refresh_token
cerrarSesionLocal()           // Limpia localStorage

// Exportados al módulo
export { 
  authService,      // login, logout, register
  pacienteService,  // perfil, estudios
  medicoService,    // opiniones, pacientes
  adminService      // médicos, estadísticas
}
```

#### **adminService.js** (ACTUALIZADO)
```javascript
export {
  crearMedico(data),        // Crear nuevo médico
  listarMedicos(),          // GET /admin/doctors
  editarMedico(id, data),   // [NUEVO] PUT /admin/doctors/{id}
  toggleMedico(id),         // Activar/desactivar
  getDashboardStats(),
  getRecentActivity(limit),
  getMedicosActivos(limit),
  getAlertasClinicas(),
  getEstudiosRecientes(limit),
}
```

---

## ESTILOS

### **Archivo:** `/src/estilos/clases.js`
```javascript
// Clases Tailwind predefinidas para reutilizar:
botonPrimario
botonSecundario
botonAmbar
botonRojoSuave
botonVerdeSuave
spinnerClase
// ... más clases
```

### **Archivo:** `/src/index.css`
```css
// Estilos globales + Tailwind directives
```

---

## CONSTANTES

### **Archivo:** `/src/constantes/catalogos.js`
```javascript
RANGOS_REFERENCIA    // Valores normales por analito
DIETAS              // Opciones de dietas recomendadas
ESPECIALIDADES_BASE // Lista de especialidades médicas
FOTOS_AVATAR        // URLs de avatares de ejemplo
```

---

## FLUJO DE AUTENTICACIÓN

```
1. Usuario hace login
2. Backend valida y devuelve:
   - access_token (JWT, 30 min)
   - refresh_token (JWT, 7 días)
3. Frontend guarda en localStorage
4. Cada request incluye access_token en header
5. Si 401 → intenta renovar con refresh_token
6. Si refresh falla → logout automático
```

---

## FLUJO DE DATOS (PACIENTE)

```
1. Paciente se registra → POST /auth/register
2. Sistema crea User + Paciente (rol='paciente')
3. Paciente sube estudio → POST /paciente/me/estudios
4. Sistema crea Estudio + Resultados
5. Médico 1 revisa → GET /medico/patients
6. Médico 1 emite opinión → POST /medico/opinion (con recomendación dietética)
7. [NUEVO] Médico 2 también puede emitir opinión sobre el MISMO estudio
8. [NUEVO] Médico 1 puede actualizar su opinión → PUT /medico/opinion/{id}
9. Paciente ve TODAS las opiniones → GET /paciente/me/estudios/{id}/opinion [devuelve lista]
10. [NUEVO] Paciente ve dieta más reciente de todas las opiniones
```

---

## STARTUP

### **Backend**
```bash
cd backend
venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### **Frontend**
```bash
cd Estudio
npm install
npm run dev  # Abre en http://localhost:5173
```

### **Docs**
- API Swagger: http://localhost:8000/docs
- API ReDoc: http://localhost:8000/redoc

---

## VARIABLES DE ENTORNO

### **Backend (.env)**
```
DATABASE_URL=postgresql+psycopg://user:pass@localhost:5433/sistema_medico
SECRET_KEY=clave_muy_larga_aleatoria_de_al_menos_32_caracteres
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
FRONTEND_URL=http://localhost:5173
DEBUG=True
```

### **Frontend (.env)**
```
VITE_API_URL=http://localhost:8000
```

---

## DIAGRAMA DE RELACIONES

```
User (users)
├── 1:1 ← Paciente (pacientes)
│         └── 1:N → Estudio (estudios)
│                   ├── 1:N → Resultado (resultados)
│                   └── 1:N → Opinion (opiniones) [CAMBIO: era 1:1, ahora 1:N]
├── 1:1 ← Medico (medicos)
├── 1:N → RefreshToken (refresh_tokens)
└── 1:N → Opinion (opiniones) [como medico_id — múltiples opiniones por médico]
```

---

## CHECKLIST FUNCIONAL

### Backend
- [x] Autenticación con JWT
- [x] Refresh tokens revocables
- [x] 3 roles de usuario (admin, medico, paciente)
- [x] Modelo de datos relacional
- [x] Validación Pydantic
- [x] Rate limiting
- [x] Logging centralizado
- [x] Manejo de errores global
- [x] Migraciones Alembic
- [x] CORS configurado

### Frontend
- [x] Login y registro
- [x] Rutas protegidas por rol
- [x] Renovación automática de tokens
- [x] Panel de paciente (estudios, gráficas, mapas)
- [x] Panel de médico (opiniones)
- [x] Panel de admin (gestión de médicos)
- [x] Responsive design (Tailwind)
- [x] Manejo de errores
- [x] Carga de archivos

---

## SEGURIDAD IMPLEMENTADA

- Contraseñas hasheadas con bcrypt
- JWT firmados y validados
- CORS configurado
- Refresh tokens revocables
- Rate limiting en endpoints
- Control de roles por endpoint
- Validación de entrada (Pydantic)
- Logs de auditoría

---

## PUNTOS CLAVE PARA MODIFICAR

1. **Agregar campos a User**: Editar `models/user.py` + migración
2. **Nuevo endpoint**: Crear archivo en `routers/` + schema en `schemas/`
3. **Cambiar lógica de negocio**: Modificar `services/`
4. **Nuevo componente React**: Crear en `components/` + usarlo en pages
5. **Cambiar estilos**: Editar `tailwind.config.js` o `estilos/clases.js`
6. **Agregar validación**: Crear schema en `schemas/`

---

**Proyecto bien estructurado y escalable. ¡Listo para modificaciones!**

---

## HISTORIAL DE CAMBIOS (v2.0.0)

### ✅ Cambios Realizados

#### **Backend (FastAPI)**
1. **Modelo Opinion** (opiniones.py)
   - ❌ Removido: `unique=True` en `estudio_id` → Permite múltiples opiniones por estudio
   - ➕ Agregado: Campo `dieta` (String, nullable) para guardar recomendación dietética

2. **Modelo Estudio** (estudio.py)
   - ❌ Cambiado: `opinion` de relación 1:1 → `opiniones` relación 1:N (lista)

3. **Endpoints - medico.py** (NUEVOS)
   - ➕ `GET /medico/mis-opiniones` → Historial de opiniones del médico
   - ➕ `GET /medico/estudios/{estudio_id}/opiniones` → Todas las opiniones de un estudio
   - ➕ `PUT /medico/opinion/{opinion_id}` → Actualizar opinión propia
   - ➕ `DELETE /medico/opinion/{opinion_id}` → Eliminar opinión propia

4. **Endpoints - paciente.py** (CAMBIOS)
   - ❌ Cambio: `GET /paciente/me/estudios/{id}/opinion` devuelve lista en lugar de objeto único
   - ➕ `DELETE /paciente/me/estudios/{estudio_id}` → Eliminar estudio propio

5. **Endpoints - admin.py** (NUEVO)
   - ➕ `PUT /admin/doctors/{doctor_id}` → Editar médico (correo, teléfono, contraseña)

6. **Schemas**
   - ➕ `OpinionUpdate` schema para actualizar opiniones
   - ➕ `MedicoUpdate` schema para editar médicos
   - 📝 Actualizado: `OpinionOut` con campos enriquecidos (paciente_nombre, tipo_estudio, fecha_estudio)

7. **main.py**
   - 📝 Versión actualizada a 2.0.0
   - 📝 Reordenamiento de routers para evitar conflictos

#### **Frontend (React)**
1. **Hooks**
   - 📝 **usePaciente.js**: Agregada lógica `cargarDietaDesdeOpiniones()` para obtener dieta más reciente
   - 📝 **useMedicoPanel.js**: Agregadas funciones de edición/borrado de opiniones
   - 📝 **useAdminPanel.js**: Agregada funcionalidad de editar médicos

2. **Pages**
   - 📝 **MedicoPanel.jsx**: Nueva interfaz con pestañas laterales, historial de opiniones, edición en vivo
   - 📝 **login.jsx**: Validación mejorada de credenciales

3. **Components (Médico)**
   - 📝 **MedicoDashboard.jsx**: Tabs para Pendientes, Alertas, Historial
   - Visualización de historial de opiniones con opción de editar/borrar

4. **Services**
   - 📝 **adminService.js**: Funciones `editarMedico()`, `listarMedicos()`

### 🎯 Casos de Uso Nuevos
- ✅ Múltiples médicos pueden opinionar sobre el mismo estudio
- ✅ Médicos pueden editar sus propias opiniones
- ✅ Médicos pueden borrar sus opiniones
- ✅ Recomendaciones dietéticas personalizadas por opinión
- ✅ Pacientes ven historial de TODAS las opiniones sobre sus estudios
- ✅ Admin puede editar información de médicos creados
- ✅ Médicos ven su historial personal de opiniones
