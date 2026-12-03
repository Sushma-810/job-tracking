import logging

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("", summary="Liveness probe (does not touch the database)")
def health():
    return {"status": "healthy", "service": "jobtrack-backend"}


@router.get("/db", summary="Readiness probe (checks the database connection)")
def health_db(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        logger.error("Database health check failed", exc_info=True)
        return JSONResponse(
            status_code=503, content={"status": "unhealthy", "service": "jobtrack-backend", "database": "unavailable"}
        )
    return {"status": "healthy", "service": "jobtrack-backend", "database": "connected"}
