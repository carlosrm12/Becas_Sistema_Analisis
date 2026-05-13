from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime

from app.database import init_db
from app.config import settings
from app.routers.routes_periods import router as periods_router
from app.routers.routes_roster import router as roster_router
from app.routers.routes_variables import router as variables_router
from app.routers.routes_sync import router as sync_router

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(periods_router)
app.include_router(roster_router)
app.include_router(variables_router)
app.include_router(sync_router)

# ==================== EVENTS ====================

@app.on_event("startup")
async def startup_event():
    """Inicializar base de datos al arrancar"""
    logger.info("=" * 60)
    logger.info("🚀 Iniciando SAIB - Sistema de Análisis de Impacto de Becas")
    logger.info("=" * 60)
    
    try:
        init_db()
        logger.info("✓ Base de datos lista")
    except Exception as e:
        logger.error(f"✗ Error inicializando BD: {str(e)}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup al apagar"""
    logger.info("=" * 60)
    logger.info("👋 Apagando SAIB")
    logger.info("=" * 60)

# ==================== HEALTH CHECK ====================

@app.get("/health", tags=["System"])
async def health_check():
    """Verificar estado del sistema"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": settings.API_TITLE,
        "version": settings.API_VERSION
    }

@app.get("/", tags=["System"])
async def root():
    """Endpoint raíz con información del API"""
    return {
        "name": settings.API_TITLE,
        "description": settings.API_DESCRIPTION,
        "version": settings.API_VERSION,
        "documentation": "/docs",
        "endpoints": {
            "periods": "/api/v1/periods",
            "roster": "/api/v1/roster",
            "variables": "/api/v1/variables",
            "sync": "/api/v1/sync"
        }
    }

# ==================== ERROR HANDLERS ====================

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Manejo global de errores"""
    logger.error(f"Error no manejado: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor"},
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )