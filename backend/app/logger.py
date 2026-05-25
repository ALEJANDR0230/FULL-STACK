"""
Logging estructurado para el Sistema Médico API.
Usa el módulo logging estándar de Python con formato JSON-friendly.
No requiere dependencias extra.
"""
import logging
import sys
from app.config import get_settings

settings = get_settings()


def setup_logging() -> logging.Logger:
    """Configura y devuelve el logger raíz de la aplicación."""
    log_level = logging.DEBUG if settings.DEBUG else logging.INFO

    # Formato legible en desarrollo, JSON-friendly en producción
    fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    date_fmt = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=log_level,
        format=fmt,
        datefmt=date_fmt,
        stream=sys.stdout,
        force=True,
    )

    # Silenciar logs muy verbosos de SQLAlchemy en producción
    if not settings.DEBUG:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
        logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)

    logger = logging.getLogger("sistema_medico")
    logger.info("Logging configurado | nivel=%s", logging.getLevelName(log_level))
    return logger


# Logger global reutilizable en todos los módulos:
# from app.logger import logger
logger = setup_logging()
