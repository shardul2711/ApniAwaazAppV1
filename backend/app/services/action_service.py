from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories import PendingActionRepository, ActivityRepository
from app.agent.confirmation import validate_pending_action
from app.core.exceptions import ActionAlreadyProcessedException, ActionExpiredException
from app.core.logging import logger


class ActionService:
    @staticmethod
    async def confirm_action(
        db: AsyncSession,
        user_id: str,
        action_id: str,
        confirmed: bool,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Validates ownership, status, expiration, and idempotency before executing confirmed action."""
        action = await PendingActionRepository.get_action_by_id(db, action_id)
        if not action:
            raise ValueError(f"Action '{action_id}' not found.")

        validate_pending_action(action, user_id)

        # Handle user rejection / cancellation
        if not confirmed:
            await PendingActionRepository.update_status(db, action_id, "rejected")
            await ActivityRepository.log_activity(
                db,
                user_id=user_id,
                title=f"Cancelled: {action.summary}",
                subtitle="Action cancelled by user",
                category="other",
                status="cancelled",
                icon="cancel",
            )
            return {
                "action_id": action_id,
                "status": "cancelled",
                "summary": f"Cancelled {action.summary}",
                "result": None,
            }

        # Handle action types
        action_type = action.action_type
        payload = action.payload or {}
        result_data: Dict[str, Any] = {}

        if action_type == "open_dialer":
            # Device Action: Instruct frontend to open native Android dialer
            phone = payload.get("phone_number", "+91 98712 34560")
            contact = payload.get("contact_name", "Family")
            await PendingActionRepository.update_status(db, action_id, "confirmed")
            result_data = {
                "device_action": "ACTION_DIAL",
                "phone_number": phone,
                "contact_name": contact,
                "uri": f"tel:{phone.replace(' ', '')}",
            }
            await ActivityRepository.log_activity(
                db,
                user_id=user_id,
                title=f"Call to {contact}",
                subtitle=f"Dialer opened for {phone}",
                category="call",
                status="succeeded",
                icon="call",
                details=result_data,
            )

        elif action_type == "grocery_checkout":
            from app.integrations.instamart.service import InstamartService
            instamart_res = await InstamartService.confirm_order(
                db, user_id=user_id, action_id=action_id, idempotency_key=idempotency_key
            )
            result_data = instamart_res

        elif action_type == "book_ride":
            # Ride booking execution
            await PendingActionRepository.update_status(db, action_id, "executed")
            booking_id = f"bk_auto_{action_id[:8]}"
            result_data = {
                "booking_id": booking_id,
                "vehicle_type": payload.get("vehicle_type", "Auto Rickshaw"),
                "pickup": payload.get("pickup", "Home (B-42 Green Park)"),
                "destination": payload.get("destination", "Max Super Speciality Hospital"),
                "fare": payload.get("fare_estimate", "₹85 - ₹95"),
                "driver_name": "Ramesh Kumar",
                "vehicle_number": "DL 1RN 4482",
                "driver_phone": "+91 98765 43210",
                "eta_minutes": 4,
                "status": "arriving",
            }
            await ActivityRepository.log_activity(
                db,
                user_id=user_id,
                title=f"Auto booked to {payload.get('destination')}",
                subtitle="Ramesh Kumar (DL 1RN 4482) · Arriving in 4 mins",
                category="ride",
                status="succeeded",
                icon="electric-rickshaw",
                details=result_data,
            )

        else:
            await PendingActionRepository.update_status(db, action_id, "executed")
            result_data = {"status": "executed", "action_type": action_type}

        return {
            "action_id": action_id,
            "status": "succeeded",
            "summary": action.summary,
            "result": result_data,
        }

    @staticmethod
    async def record_device_action_result(
        db: AsyncSession,
        user_id: str,
        action_id: str,
        device_action_type: str,
        success: bool,
        result_data: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Receives Android device action execution outcome from React Native."""
        action = await PendingActionRepository.get_action_by_id(db, action_id)
        if action:
            new_status = "executed" if success else "failed"
            await PendingActionRepository.update_status(db, action_id, new_status)

        status_text = "succeeded" if success else "failed"
        await ActivityRepository.log_activity(
            db,
            user_id=user_id,
            title=f"Device Action: {device_action_type}",
            subtitle=f"Status: {status_text}" if success else f"Error: {error_message or 'Unknown error'}",
            category="call" if "dialer" in device_action_type else "other",
            status=status_text,
            icon="phone-android",
            details=result_data or {},
        )
        return {
            "action_id": action_id,
            "status": status_text,
            "recorded": True,
        }
