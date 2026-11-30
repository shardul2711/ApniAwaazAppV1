from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any
from app.database.session import get_db
from app.database.repositories import UserRepository, PendingActionRepository
from app.schemas.common import ApiResponse
from app.schemas.actions import (
    ActionConfirmRequest,
    ActionConfirmResponse,
    PendingActionResponse,
    DeviceActionResultRequest,
)
from app.services.action_service import ActionService

router = APIRouter(prefix="/api/v1", tags=["Actions"])


@router.post("/actions/confirm", response_model=ApiResponse[ActionConfirmResponse])
async def confirm_action(
    req: ActionConfirmRequest, db: AsyncSession = Depends(get_db)
):
    """Confirms or cancels a pending consequential action with safety and idempotency checks."""
    user = await UserRepository.get_or_create_default_user(db)
    res = await ActionService.confirm_action(
        db,
        user_id=user.id,
        action_id=req.action_id,
        confirmed=req.confirmed,
        idempotency_key=req.idempotency_key,
    )
    return ApiResponse(
        status="success",
        message="Action processed successfully.",
        data=ActionConfirmResponse(
            action_id=res["action_id"],
            status=res["status"],
            summary=res["summary"],
            result=res.get("result"),
        ),
    )


@router.get("/actions/pending", response_model=ApiResponse[List[PendingActionResponse]])
async def list_pending_actions(db: AsyncSession = Depends(get_db)):
    """Lists active pending actions awaiting user confirmation."""
    user = await UserRepository.get_or_create_default_user(db)
    actions = await PendingActionRepository.get_pending_actions(db, user.id)
    data = [
        PendingActionResponse(
            action_id=act.id,
            type=act.action_type,
            summary=act.summary,
            spoken_summary=act.spoken_summary,
            requires_confirmation=True,
            payload=act.payload,
            status=act.status,
            expires_at=act.expires_at,
        )
        for act in actions
    ]
    return ApiResponse(
        status="success",
        message="Pending actions retrieved.",
        data=data,
    )


@router.post("/device-actions/result", response_model=ApiResponse[Dict[str, Any]])
async def record_device_action_result(
    req: DeviceActionResultRequest, db: AsyncSession = Depends(get_db)
):
    """Receives Android device action execution report from React Native."""
    user = await UserRepository.get_or_create_default_user(db)
    res = await ActionService.record_device_action_result(
        db,
        user_id=user.id,
        action_id=req.action_id,
        device_action_type=req.device_action_type,
        success=req.success,
        result_data=req.result_data,
        error_message=req.error_message,
    )
    return ApiResponse(
        status="success",
        message="Device action outcome recorded.",
        data=res,
    )
