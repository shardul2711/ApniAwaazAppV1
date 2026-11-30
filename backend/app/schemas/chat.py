from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from app.schemas.actions import PendingActionResponse


class ChatMessageRequest(BaseModel):
    conversation_id: Optional[str] = Field(default=None, description="Active conversation UUID")
    message: str = Field(description="User spoken transcript or typed command")
    language: str = Field(default="hi", description="Language code: hi, mr, en")
    user_context: Optional[Dict[str, Any]] = Field(default=None, description="Client state context")


class ChatMessageResponse(BaseModel):
    conversation_id: str
    message: str
    spoken_response: str
    language: str
    detected_intent: Optional[str] = None
    action: Optional[PendingActionResponse] = None
    data: Optional[Dict[str, Any]] = None
