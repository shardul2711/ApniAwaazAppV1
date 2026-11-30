from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone, timedelta
from app.database.session import get_db
from app.database.repositories import (
    UserRepository,
    ConversationRepository,
    PendingActionRepository,
    ActivityRepository,
)
from app.schemas.common import ApiResponse
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.schemas.actions import PendingActionResponse
from app.agent.graph import assistant_graph

router = APIRouter(prefix="/api/v1/chat", tags=["Chat"])


@router.post("/message", response_model=ApiResponse[ChatMessageResponse])
async def process_chat_message(
    req: ChatMessageRequest, db: AsyncSession = Depends(get_db)
):
    """Main conversational entry point for voice commands and typed fallback."""
    user = await UserRepository.get_or_create_default_user(db)
    conv = await ConversationRepository.get_or_create_conversation(
        db, user_id=user.id, conversation_id=req.conversation_id, language=req.language
    )

    # Log incoming user message
    await ConversationRepository.add_message(
        db,
        conversation_id=conv.id,
        sender="user",
        content=req.message,
        language=req.language,
    )

    # Execute LangGraph assistant
    initial_state = {
        "user_id": user.id,
        "elder_name": user.elder_name,
        "conversation_id": conv.id,
        "user_text": req.message,
        "language": req.language,
        "user_preferences": req.user_context or {},
    }

    result = await assistant_graph.ainvoke(initial_state)

    detected_intent = result.get("detected_intent", "general_conversation")
    display_message = result.get("display_message", "")
    spoken_response = result.get("spoken_response", display_message)
    pending_action_data = result.get("pending_action")
    action_result_data = result.get("action_result")

    # Persist pending action if confirmation is required
    action_resp: Optional[PendingActionResponse] = None
    if pending_action_data:
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
        saved_action = await PendingActionRepository.create_action(
            db,
            user_id=user.id,
            conversation_id=conv.id,
            action_type=pending_action_data["type"],
            summary=pending_action_data["summary"],
            spoken_summary=pending_action_data.get("spoken_summary"),
            payload=pending_action_data.get("payload", {}),
            expires_minutes=15,
        )
        action_resp = PendingActionResponse(
            action_id=saved_action.id,
            type=saved_action.action_type,
            summary=saved_action.summary,
            spoken_summary=saved_action.spoken_summary,
            requires_confirmation=True,
            payload=saved_action.payload,
            status=saved_action.status,
            expires_at=saved_action.expires_at,
        )

        # Log pending activity
        category = "ride" if "ride" in saved_action.action_type else "call" if "call" in saved_action.action_type else "grocery"
        await ActivityRepository.log_activity(
            db,
            user_id=user.id,
            title=saved_action.summary,
            subtitle="Awaiting your confirmation",
            category=category,
            status="awaiting_confirmation",
            icon="schedule",
            details=saved_action.payload,
        )

    # Log assistant response message
    await ConversationRepository.add_message(
        db,
        conversation_id=conv.id,
        sender="assistant",
        content=display_message,
        language=result.get("language", req.language),
        intent=detected_intent,
    )

    return ApiResponse(
        status="success",
        message="Message processed successfully.",
        data=ChatMessageResponse(
            conversation_id=conv.id,
            message=display_message,
            spoken_response=spoken_response,
            language=result.get("language", req.language),
            detected_intent=detected_intent,
            action=action_resp,
            data=action_result_data,
        ),
    )
