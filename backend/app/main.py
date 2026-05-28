from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.config import get_settings
from app.logger import logger
from app.routers import auth, admin, medico, paciente, admin_dashboard, medico_dashboard

settings = get_settings()

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Sistema Médico API",
    version="2.0.0",
    description="API REST para gestión de estudios médicos y pacientes",
)

# ── Middlewares ────────────────────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

origins = list({
    settings.FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
})

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Logging de requests ────────────────────────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    logger.info(
        "request | method=%s path=%s status=%s",
        request.method,
        request.url.path,
        response.status_code,
    )
    return response


# ── Manejadores de errores globales ────────────────────────────────────────────
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(
        "validation_error | path=%s errors=%s",
        request.url.path,
        exc.errors(),
    )
    simplified = [
        {"campo": ".".join(str(loc) for loc in e["loc"]), "mensaje": e["msg"]}
        for e in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"errores": simplified})


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "unhandled_exception | path=%s error=%s",
        request.url.path,
        str(exc),
        exc_info=True,
    )
    response = JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor. Por favor intenta más tarde."},
    )
    response.headers["Access-Control-Allow-Origin"] = request.headers.get("origin", "*")
    response.headers["Access-Control-Allow-Credentials"] = "true"
    return response


# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(admin_dashboard.router)
app.include_router(medico_dashboard.router)
app.include_router(medico.router)
app.include_router(paciente.router)

logger.info("Sistema Médico API v%s iniciada", app.version)


@app.get("/", tags=["Health"])
async def root():
    return {"message": "Sistema Médico API v2.0 — Funcionando correctamente"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}