from datetime import datetime, timezone
from typing import Dict, Any, Optional
from app.core.exceptions import ActionExpiredException, ActionAlreadyProcessedException


CONSEQUENTIAL_INTENTS = {
    "grocery_checkout",
    "ride_booking",
    "initiate_call",
}


def is_consequential_action(intent: str) -> bool:
    """Returns True if the intent requires explicit elder confirmation before execution."""
    return intent in CONSEQUENTIAL_INTENTS


def validate_pending_action(action_record: Any, user_id: str) -> None:
    """Validates ownership, expiration, and status of a pending action."""
    if not action_record:
        raise ValueError("Pending action not found.")

    if action_record.user_id != user_id:
        raise PermissionError("User does not have permission to confirm this action.")

    if action_record.status != "awaiting_confirmation":
        raise ActionAlreadyProcessedException(action_record.id)

    # Check expiration
    now = datetime.now(timezone.utc)
    # Ensure tz-aware
    expires_at = action_record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if now > expires_at:
        raise ActionExpiredException(action_record.id)
