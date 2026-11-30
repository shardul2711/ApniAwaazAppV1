from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any
from app.database.session import get_db
from app.database.repositories import UserRepository, ActivityRepository
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/api/v1/activity", tags=["Activity"])

@router.get("", response_model=ApiResponse[List[Dict[str, Any]]])
async def get_activity_history(limit: int = 50, db: AsyncSession = Depends(get_db)):
    user = await UserRepository.get_or_create_default_user(db)
    activities = await ActivityRepository.get_activities(db, user.id, limit=limit)
    items = [
        {
            "id": act.id,
            "title": act.title,
            "subtitle": act.subtitle,
            "category": act.category,
            "status": act.status,
            "icon": act.icon,
            "timestamp": act.created_at.isoformat() if act.created_at else None,
            "details": act.details,
        }
        for act in activities
    ]
    return ApiResponse(
        status="success",
        message="Activity history retrieved.",
        data=items,
    )
