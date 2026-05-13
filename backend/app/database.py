from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Crear engine con configuración para producción
engine = create_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    poolclass=NullPool,  # Mejor para aplicaciones containerizadas
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db() -> Session:
    """Generador de dependencia para FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Inicializar base de datos (crear tablas)"""
    from app.models import Base
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✓ Base de datos inicializada correctamente")
    except Exception as e:
        logger.error(f"✗ Error al inicializar BD: {str(e)}")
        raise