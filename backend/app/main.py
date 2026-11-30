from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.core.exceptions import ApniAwaazException
from app.database.session import init_db
from app.api.health import router as health_router
from app.api.auth import router as auth_router
from app.api.activity import router as activity_router
from app.api.integrations import router as integrations_router
from app.api.chat import router as chat_router
from app.api.actions import router as actions_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Starting Apni Awaaz Backend...")
    await init_db()
    yield
    logger.info("Shutting down Apni Awaaz Backend...")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Multilingual Voice-First Accessibility Assistant API for older adults and individuals benefiting from accessible interaction.",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Exception Handlers
@app.exception_handler(ApniAwaazException)
async def apni_awaaz_exception_handler(request: Request, exc: ApniAwaazException):
    return JSONResponse(
        status_code=400,
        content={
            "status": "error",
            "message": exc.message,
            "error": exc.code,
            "data": None,
        },
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled server error on {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "An unexpected error occurred while processing the request.",
            "error": "INTERNAL_SERVER_ERROR",
            "data": None,
        },
    )

# Include Routers
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(actions_router)
app.include_router(activity_router)
app.include_router(integrations_router)
