from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
from app.database.session import get_db
from app.database.repositories import UserRepository
from app.core.security import create_access_token
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])

class SessionInitResponse(BaseModel):
    user_id: str
    elder_name: str
    preferred_language: str
    token: str

@router.post("/session", response_model=ApiResponse[SessionInitResponse])
async def init_user_session(db: AsyncSession = Depends(get_db)):
    """Initializes or retrieves the active user profile and session token."""
    user = await UserRepository.get_or_create_default_user(db)
    token = create_access_token(subject=user.id)
    return ApiResponse(
        status="success",
        message="Session initialized successfully.",
        data=SessionInitResponse(
            user_id=user.id,
            elder_name=user.elder_name,
            preferred_language=user.preferred_language,
            token=token,
        ),
    )
