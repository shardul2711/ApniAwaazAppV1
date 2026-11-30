from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import text
from app.core.config import settings
from app.schemas.common import ApiResponse, HealthStatus
from app.database.session import get_db

router = APIRouter(tags=["Health"])

@router.get("/health", response_model=ApiResponse[HealthStatus])
async def health_check():
    return ApiResponse(
        status="success",
        message="Apni Awaaz Backend is healthy and running.",
        data=HealthStatus(
            status="healthy",
            app=settings.APP_NAME,
            version=settings.APP_VERSION,
            environment=settings.APP_ENV,
            database="connected",
        ),
    )

@router.get("/ready", response_model=ApiResponse[dict])
async def readiness_probe(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        return ApiResponse(
            status="success",
            message="Readiness check passed.",
            data={"ready": True, "database": "healthy"},
        )
    except Exception as e:
        return ApiResponse(
            status="degraded",
            message=f"Database probe failed: {str(e)}",
            data={"ready": False, "database": "unreachable"},
        )
