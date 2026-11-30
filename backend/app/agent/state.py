from typing import TypedDict, Optional, List, Dict, Any


class AssistantState(TypedDict, total=False):
    # User and session info
    user_id: str
    elder_name: str
    conversation_id: str
    user_text: str
    language: str  # hi, mr, en
    user_preferences: Dict[str, Any]
    conversation_history: List[Dict[str, str]]

    # Routing and classification
    detected_intent: str
    entities: Dict[str, Any]
    missing_info: List[str]
    followup_question: Optional[str]

    # Integration selection
    selected_integration: Optional[str]  # instamart, uber, namma_yatri, android_device
    provider_available: bool

    # Confirmation and safety
    requires_confirmation: bool
    pending_action: Optional[Dict[str, Any]]
    action_result: Optional[Dict[str, Any]]

    # Output responses
    display_message: str
    spoken_response: str
    error_message: Optional[str]
